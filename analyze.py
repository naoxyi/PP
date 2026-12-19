"""Descriptive statistics of the validated demonstration report."""
import argparse
import csv
import json
import statistics as st
from pathlib import Path
from check import read_report

def describe(values):
    return {"n": len(values), "sum": sum(values),
            "mean": st.mean(values), "median": st.median(values),
            "sample_sd": st.stdev(values) if len(values) > 1 else None,
            "min": min(values), "max": max(values)}

def calculate(rows):
    planned = [r[3] for r in rows]
    actual = [r[4] for r in rows]
    corr = (st.correlation(planned, actual)
            if len(rows) > 1 and len(set(planned)) > 1
            and len(set(actual)) > 1 else None)
    return {"planned": describe(planned), "actual": describe(actual),
            "pearson_r": corr,
            "shortfall": describe([p-a for p, a in zip(planned, actual)])}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--csv", type=Path, default=Path("analysis_input.csv"))
    args = parser.parse_args()
    if args.input.resolve() == args.csv.resolve():
        parser.exit(2, "ERROR: input and output must differ\n")
    try:
        rows = read_report(args.input)
        values = calculate(rows)
        with args.csv.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, delimiter=";")
            writer.writerow(["planned", "actual"])
            writer.writerows((row[3], row[4]) for row in rows)
    except (OSError, ValueError, UnicodeError, csv.Error) as err:
        parser.exit(1, f"ERROR: {err}\n")
    print(json.dumps(values, indent=2))

if __name__ == "__main__":
    main()
