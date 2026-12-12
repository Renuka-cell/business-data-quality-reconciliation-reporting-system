import json
from decimal import Decimal
from pathlib import Path

import pandas as pd

project_root = Path(__file__).resolve().parents[1]
data_directory = project_root / "data" / "raw"

settings_path = project_root / "config" / "validation_rules.json"
with settings_path.open(encoding="utf-8") as settings_file:
    settings = json.load(settings_file)

rule = settings["amount_reconciliation"]


def read_csv(filename):
    return pd.read_csv(
        data_directory / filename, dtype="string", keep_default_na=False
    )


orders = read_csv(rule["orders_file"])
payments = read_csv(rule["payments_file"])

order_ids = orders[rule["order_id_column"]].str.strip()
if order_ids.eq("").any() or order_ids.duplicated().any():
    raise ValueError("Order IDs must be filled and unique for reconciliation.")

payment_status = payments[rule["payment_status_column"]].str.strip()
successful = payments.loc[payment_status == rule["successful_status"]]

payment_order_ids = successful[rule["payment_order_id_column"]].str.strip()
payment_amounts = successful[rule["payment_amount_column"]].map(Decimal)
paid_by_order = payment_amounts.groupby(payment_order_ids).sum()

expected = orders[rule["order_amount_column"]].map(Decimal)
matched_payments = order_ids.map(paid_by_order)
received = matched_payments.fillna(Decimal("0.00"))
difference = received - expected

status = pd.Series("Matched", index=orders.index)
status.loc[difference < 0] = "Below order amount"
status.loc[difference > 0] = "Above order amount"
status.loc[matched_payments.isna()] = "No successful payment"

report = pd.DataFrame({
    "order_id": order_ids,
    "order_status": orders[rule["order_status_column"]],
    "order_amount": expected,
    "successful_payment_total": received,
    "difference": difference,
    "reconciliation_status": status,
})

report_directory = project_root / "reports"
report_directory.mkdir(exist_ok=True)
report_path = report_directory / "payment_reconciliation.csv"

report.to_csv(report_path, index=False, encoding="utf-8-sig")
print(f"Compared {len(report)} orders.")
print(report["reconciliation_status"].value_counts().to_string())
print(f"Report saved to {report_path}")

follow_up_statuses = rule.get("follow_up_order_statuses", [])

selected_order_status = report["order_status"].str.strip().isin(follow_up_statuses)
payment_shortfall = report["reconciliation_status"].isin(
    ["No successful payment", "Below order amount"]
)

follow_up = report.loc[selected_order_status & payment_shortfall]
follow_up = follow_up.sort_values("difference")

follow_up_path = report_directory / "payment_follow_up.csv"
follow_up.to_csv(follow_up_path, index=False, encoding="utf-8-sig")

print(f"Orders to review: {len(follow_up)}")
print(f"Follow-up report saved to {follow_up_path}")


if "refund_reconciliation" in settings:
    refund_rule = settings["refund_reconciliation"]
    refunds = read_csv(refund_rule["file"])

    refund_status = refunds[refund_rule["status_column"]].str.strip()
    completed = refunds.loc[refund_status == refund_rule["completed_status"]]

    refund_order_ids = completed[refund_rule["order_id_column"]].str.strip()
    refund_amounts = completed[refund_rule["amount_column"]].map(Decimal)
    completed_by_order = refund_amounts.groupby(refund_order_ids).sum()

    refund_report = completed_by_order.rename_axis("order_id").reset_index(
        name="completed_refund_total"
    )

    paid_by_order = report.set_index("order_id")["successful_payment_total"]
    paid = refund_report["order_id"].map(paid_by_order)
    net_collected = paid - refund_report["completed_refund_total"]

    refund_report["successful_payment_total"] = paid
    refund_report["net_collected"] = net_collected
    refund_report["refund_check"] = "Within collected amount"
    refund_report.loc[net_collected < 0, "refund_check"] = "Refund exceeds collection"
    refund_report.loc[paid.isna(), "refund_check"] = "Missing order"

    refund_report_path = report_directory / "refund_reconciliation.csv"
    refund_report.to_csv(refund_report_path, index=False, encoding="utf-8-sig")
    print(f"Orders with completed refunds: {len(refund_report)}")
    print(refund_report["refund_check"].value_counts().to_string())
    print(f"Refund report saved to {refund_report_path}")