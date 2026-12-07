#!/usr/bin/env python3
"""Convert the survey workbook to data for the web app."""
import datetime
import json
import sys
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = ("Region", "District", "Location", "Interaction Timestamp (-08:00 GMT)",
            "Store", "Representative", "Customer Satisfaction", "Likelihood to Recommend",
            "Resolution", "Customer Feedback - EN")


def text(value):
    if value is None:
        return ""
    if isinstance(value, (datetime.datetime, datetime.date)):
        return value.isoformat(sep=" ") if isinstance(value, datetime.datetime) else value.isoformat()
    return str(value).strip()


def convert(source, destination):
    workbook = load_workbook(source, read_only=True, data_only=True)
    try:
        if len(workbook.worksheets) < 2:
            raise ValueError("The workbook must contain a survey sheet and a final date sheet.")
        sheet = workbook.worksheets[0]
        headers = next(sheet.iter_rows(min_row=1, max_row=1, values_only=True), ())
        if tuple(text(value) for value in headers[:10]) != EXPECTED:
            raise ValueError("The first sheet's columns A–J do not match the expected survey headers.")
        report_date = workbook.worksheets[-1]["A1"].value
        if not isinstance(report_date, (datetime.datetime, datetime.date)):
            raise ValueError("The final sheet's A1 must contain an Excel date.")

        locations = {}
        if "Location List" in workbook.sheetnames:
            location_rows = workbook["Location List"].iter_rows(values_only=True)
            location_headers = next(location_rows, ())
            required = ("Qualtrics Store Name", "STORE NAME", "DISTRICT", "REGION")
            names = [text(value) for value in location_headers]
            if not all(name in names for name in required):
                raise ValueError("Location List is missing required lookup columns.")
            indices = [names.index(name) for name in required]
            for row in location_rows:
                store, location, district, region = (text(row[i]) for i in indices)
                if not store:
                    continue
                entry = (region, district, location)
                if store in locations and locations[store] != entry:
                    raise ValueError(f"Location List has conflicting entries for {store!r}.")
                locations[store] = entry

        rows = []
        for number, row in enumerate(sheet.iter_rows(min_row=2, max_col=10, values_only=True), 2):
            if not any(value is not None and value != "" for value in row):
                continue
            region, district, location, timestamp, store, representative, score, _, resolution, feedback = row
            lookup = locations.get(text(store), ("", "", ""))
            region, district, location = [text(value) or lookup[i] for i, value in enumerate((region, district, location))]
            if score is not None and score != "":
                if isinstance(score, bool) or not isinstance(score, (int, float)) or score not in range(11):
                    raise ValueError(f"Invalid satisfaction score on row {number}: {score!r}")
                score = int(score)
            else:
                score = None
            rows.append({"region": region, "district": district, "location": location,
                         "timestamp": text(timestamp), "store": text(store),
                         "representative": text(representative), "score": score,
                         "resolution": text(resolution), "feedback": text(feedback)})
        if not rows:
            raise ValueError("The survey sheet contains no data rows.")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps({"reportDate": report_date.date().isoformat()
                                           if isinstance(report_date, datetime.datetime)
                                           else report_date.isoformat(), "rows": rows},
                                          ensure_ascii=False), encoding="utf-8")
    finally:
        workbook.close()


if __name__ == "__main__":
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "Central_CSAT.xlsx"
    destination = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "data" / "csat.json"
    try:
        convert(source, destination)
    except (OSError, ValueError) as error:
        sys.exit(f"Conversion failed: {error}")
    print(f"Converted {source} to {destination}")
