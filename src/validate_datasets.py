import json
from pathlib import Path

import pandas as pd

project_root = Path(__file__).resolve().parents[1]
settings_path = project_root / "config" / "validation_rules.json"
data_directory = project_root / "data" / "raw"

with settings_path.open(encoding="utf-8") as settings_file:
    settings = json.load(settings_file)

results = []
issues = []


def read_values(filename, column):
    data = pd.read_csv(
        data_directory / filename,
        dtype={column: "string"},
        keep_default_na=False,
    )
    return data[column].str.strip()


def record_result(rule, filename, column, passed, details, reference=""):
    status = "PASS" if passed else "FAIL"
    results.append({
        "file": filename,
        "column": column,
        "rule": rule,
        "reference": reference,
        "status": status,
        "details": details,
    })
    print(f"{status} - {details}")

def record_issues(rule, filename, column, affected_rows, reference=""):
    for index, value in affected_rows.items():
        issues.append({
            "file": filename,
            "column": column,
            "rule": rule,
            "data_row": index + 1,
            "value": value,
            "reference": reference,
        })


for rule in settings.get("unique", []):
    filename = rule["file"]
    column = rule["column"]

    values = read_values(filename, column)
    duplicate_mask = (values != "") & values.duplicated(keep=False)
    duplicate_rows = values[duplicate_mask]
    repeated_values = duplicate_rows.unique()

    passed = len(repeated_values) == 0
    if passed:
        details = "All filled values are unique."
    else:
        details = f"Repeated values: {', '.join(repeated_values)}"

    print(f"{filename} | {column}")
    record_result("unique", filename, column, passed, details)
    record_issues("unique", filename, column, duplicate_rows)

for rule in settings.get("references", []):
    filename = rule["file"]
    column = rule["column"]
    reference_file = rule["reference_file"]
    reference_column = rule["reference_column"]

    source_values = read_values(filename, column)
    reference_values = read_values(reference_file, reference_column)
    filled_values = source_values[source_values != ""]
    unmatched_values = filled_values[~filled_values.isin(reference_values)].unique()

    passed = len(unmatched_values) == 0
    if passed:
        details = "All filled values have a match."
    else:
        details = f"Values without a match: {', '.join(unmatched_values)}"

    reference = f"{reference_file} | {reference_column}"
    print(f"{filename} | {column} -> {reference}")
    record_result("references", filename, column, passed, details, reference=reference)

for rule in settings.get("required", []):
    filename = rule["file"]
    column = rule["column"]

    values = read_values(filename, column)
    blank_rows = values[values == ""]
    blank_count = len(blank_rows)

    passed = blank_count == 0
    if passed:
        details = "All values are filled."
    else:
        details = f"{blank_count} blank value(s)."

    print(f"{filename} | {column} | required")
    record_result("required", filename, column, passed, details)
    record_issues("required", filename, column, blank_rows)

report_directory = project_root / "reports"
report_directory.mkdir(exist_ok=True)
report_path = report_directory / "validation_report.csv"

report_columns = ["file", "column", "rule", "reference", "status", "details"]
report = pd.DataFrame(results, columns=report_columns)
report.to_csv(report_path, index=False, encoding="utf-8-sig")

print(f"\nReport saved to {report_path}")

issue_report_path = report_directory / "validation_issues.csv"
issue_columns = ["file", "column", "rule", "data_row", "value", "reference"]

issue_report = pd.DataFrame(issues, columns=issue_columns)
issue_report.to_csv(issue_report_path, index=False, encoding="utf-8-sig")

print(f"Issue report saved to {issue_report_path}")