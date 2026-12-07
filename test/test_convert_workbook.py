import datetime
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from openpyxl import Workbook

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("converter", ROOT / "scripts" / "convert_workbook.py")
converter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(converter)


class ConvertTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.source = Path(self.tmp.name) / "survey.xlsx"
        self.output = Path(self.tmp.name) / "data.json"
        self.book = Workbook()
        sheet = self.book.active
        sheet.append(list(converter.EXPECTED))
        sheet.append([None, None, None, datetime.datetime(2026, 11, 1, 14, 53), "store", "rep", 0, 7, "Yes", "Helpful service"])
        sheet.append(["WEST", "D2", "Location 2", datetime.datetime(2026, 11, 2), "other", "rep2", 10, None, None, None])
        locations = self.book.create_sheet("Location List")
        locations.append(["Qualtrics Store Name", "STORE NAME", "DISTRICT", "REGION"])
        locations.append(["store", "Location 1", "D1", "CENTRAL"])
        self.book.create_sheet("Date")["A1"] = datetime.datetime(2026, 11, 26)

    def run_converter(self):
        self.book.save(self.source)
        converter.convert(self.source, self.output)
        return json.loads(self.output.read_text())

    def test_reads_rows_lookup_score_zero_and_last_sheet_date(self):
        data = self.run_converter()
        self.assertEqual(data["reportDate"], "2026-11-26")
        self.assertEqual(data["rows"][0], {
            "region": "CENTRAL", "district": "D1", "location": "Location 1",
            "timestamp": "2026-11-01 14:53:00", "store": "store",
            "representative": "rep", "score": 0, "resolution": "Yes", "feedback": "Helpful service",
        })
        self.assertEqual(data["rows"][1]["region"], "WEST")
        self.assertEqual(data["rows"][1]["resolution"], "")
        self.assertEqual(data["rows"][1]["feedback"], "")

    def test_rejects_bad_date_and_score(self):
        self.book["Date"]["A1"] = "not a date"
        with self.assertRaisesRegex(ValueError, "A1"):
            self.run_converter()
        self.book["Date"]["A1"] = datetime.datetime(2026, 11, 26)
        self.book.worksheets[0]["G2"] = 11
        with self.assertRaisesRegex(ValueError, "score"):
            self.run_converter()

    def test_retains_feedback_only_row(self):
        self.book.worksheets[0].append([None] * 9 + ["  Please follow up  "])
        data = self.run_converter()
        self.assertEqual(data["rows"][-1]["feedback"], "Please follow up")

    def test_rejects_wrong_headers(self):
        self.book.worksheets[0]["J1"] = "Unexpected"
        with self.assertRaisesRegex(ValueError, "headers"):
            self.run_converter()


if __name__ == "__main__":
    unittest.main()
