"""Validate a synthetic office report and aggregate approved rows."""
import argparse
import csv
import re
from collections import defaultdict
from datetime import date
from pathlib import Path

FIELDS = ["report_id", "date", "category", "planned", "actual"]
CATEGORIES = {"Tables", "Charts", "Reports"}

def read_report(path):
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter=";", strict=True)
        if reader.fieldnames != FIELDS:
            raise ValueError("Invalid header")
        seen = set()
        rows = []
        for number, row in enumerate(reader, 2):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Row {number}: wrong field count")
            key = row["report_id"].strip().upper()
            if not re.fullmatch(r"R[0-9]{3,8}", key) or key in seen:
                raise ValueError(f"Row {number}: invalid or duplicate ID")
            seen.add(key)
            day = date.fromisoformat(row["date"])
            if day.isoformat() != row["date"]:
                raise ValueError(f"Row {number}: expected YYYY-MM-DD")
            if row["category"] not in CATEGORIES:
                raise ValueError(f"Row {number}: unknown category")
            values = [row[field].strip() for field in ("planned", "actual")]
            if not all(re.fullmatch(r"[0-9]{1,9}", value) for value in values):
                raise ValueError(f"Row {number}: expected nonnegative integer")
            rows.append((key, day, row["category"], *map(int, values)))
        if not rows:
            raise ValueError("Empty report")
        return rows

def validate(path):
    try:
        read_report(path)
        return True
    except (OSError, UnicodeError, ValueError, csv.Error):
        return False

def summarize(rows, destination):
    totals = defaultdict(lambda: [0, 0])
    for _, _, category, planned, actual in rows:
        totals[category][0] += planned
        totals[category][1] += actual
    with open(destination, "w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream, delimiter=";")
        writer.writerow(["category", "planned", "actual"])
        for category, (planned, actual) in sorted(totals.items()):
            writer.writerow([category, planned, actual])

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, default=Path("summary.csv"))
    args = parser.parse_args()
    if args.input.resolve() == args.out.resolve():
        parser.exit(2, "ERROR: input and output must differ\n")
    try:
        rows = read_report(args.input)
        summarize(rows, args.out)
    except (OSError, UnicodeError, ValueError, csv.Error) as error:
        parser.exit(1, f"ERROR: {error}\n")
    print(f"OK: {len(rows)} rows; written {args.out}")

if __name__ == "__main__":
    main()
