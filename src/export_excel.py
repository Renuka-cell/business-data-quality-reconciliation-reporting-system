import json
from pathlib import Path

import pandas as pd

project_root = Path(__file__).resolve().parents[1]
report_directory = project_root / "reports"
config_path = project_root / "config" / "validation_rules.json"

with config_path.open(encoding="utf-8") as config_file:
    settings = json.load(config_file)

report_files = {
    "Validation": "validation_report.csv",
    "Issues": "validation_issues.csv",
}

if "amount_reconciliation" in settings:
    report_files["Payments"] = "payment_reconciliation.csv"
    report_files["Follow-up"] = "payment_follow_up.csv"

    if "refund_reconciliation" in settings:
        report_files["Refunds"] = "refund_reconciliation.csv"

tables = {}
for sheet_name, filename in report_files.items():
    tables[sheet_name] = pd.read_csv(
        report_directory / filename,
        dtype={"order_id": "string", "value": "string"},
        keep_default_na=False,
        na_values={"successful_payment_total": [""], "net_collected": [""]},
    )

validation = tables["Validation"]
metrics = [
    ("Validation checks run", len(validation)),
    ("Validation checks with failures", int(validation["status"].eq("FAIL").sum())),
    ("Issue rows", len(tables["Issues"])),
]

if "Payments" in tables:
    payments = tables["Payments"]
    counts = payments["reconciliation_status"].value_counts()
    metrics.extend([
        ("Orders compared", len(payments)),
        ("Matched orders", int(counts.get("Matched", 0))),
        ("Orders with no successful payment", int(counts.get("No successful payment", 0))),
        ("Orders for follow-up", len(tables["Follow-up"])),
    ])

if "Refunds" in tables:
    refunds = tables["Refunds"]
    metrics.extend([
        ("Orders with completed refunds", len(refunds)),
        ("Refund exceptions", int(refunds["refund_check"].ne("Within collected amount").sum())),
    ])

summary = pd.DataFrame(metrics, columns=["Metric", "Count"])
workbook_tables = {"Summary": summary, **tables}
workbook_path = report_directory / "data_quality_report.xlsx"

with pd.ExcelWriter(
    workbook_path,
    engine="xlsxwriter",
    engine_kwargs={"options": {"strings_to_formulas": False, "strings_to_urls": False}},
) as writer:
    for sheet_name, table in workbook_tables.items():
        table.to_excel(writer, sheet_name=sheet_name, index=False)
        worksheet = writer.sheets[sheet_name]
        worksheet.freeze_panes(1, 0)
        worksheet.autofilter(0, 0, len(table), len(table.columns) - 1)
        worksheet.autofit(max_width=420)

print(f"Excel workbook saved to {workbook_path}")