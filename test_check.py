import tempfile
import unittest
from pathlib import Path
from check import validate

HEADER = "report_id;date;category;planned;actual\n"
ROW = "R001;2026-12-12;Tables;12;10\n"

class ReviewTests(unittest.TestCase):
    def check(self, text, expected):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.csv"
            path.write_text(text, encoding="utf-8")
            self.assertEqual(validate(path), expected)

    def test_01_valid(self): self.check(HEADER + ROW, True)
    def test_02_empty(self): self.check(HEADER, False)
    def test_03_duplicate(self): self.check(HEADER + ROW * 2, False)
    def test_04_normalized_duplicate(self):
        self.check(HEADER + ROW + " r001 ;2026-12-13;Charts;2;1\n", False)
    def test_05_negative(self):
        self.check(HEADER + ROW.replace(";12;10", ";-1;10"), False)
    def test_06_bad_date(self):
        self.check(HEADER + ROW.replace("12-12", "02-30"), False)
    def test_07_bad_category(self):
        self.check(HEADER + ROW.replace("Tables", "Other"), False)
    def test_08_extra_field(self): self.check(HEADER + ROW.rstrip() + ";extra\n", False)
    def test_09_blank_id(self): self.check(HEADER + ROW.replace("R001", "   "), False)
    def test_10_bad_number(self): self.check(HEADER + ROW.replace(";12;10", ";12.5;10"), False)
    def test_11_missing_header(self): self.check(ROW, False)
    def test_12_missing_file(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertFalse(validate(Path(folder) / "missing.csv"))

if __name__ == "__main__":
    unittest.main(verbosity=2)
