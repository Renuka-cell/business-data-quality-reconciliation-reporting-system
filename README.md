# Business Data Quality Reconciliation and Reporting System

This Python pipeline profiles CSV files, checks data quality rules from JSON, and produces CSV and Excel reports. The e-commerce demo compares successful collections with order amounts, flags orders for payment follow-up, and checks whether completed refunds are covered by the amount collected.

## Quick start

The demo was built with Python 3.13 and Windows PowerShell. Run these commands from the project folder.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Place the CSVs listed in `config/validation_rules.json` in `data/raw/`. The e-commerce configuration uses `customers.csv`, `orders.csv`, `payments.csv`, and `refunds.csv`. It may also include `employees_test.csv` to demonstrate how the validator reports a duplicate.

In a fresh demo copy, generate the four e-commerce files with these commands.

```powershell
python src/generate_datasets.py
python src/generate_transactions.py
```

If the configuration includes the employee test rule, the matching fixture is a CSV with this content.

```csv
employee_id,name
E101,Asha
E102,Rahul
E101,Priya
```

Run the pipeline and open the workbook.

```powershell
python src/run_pipeline.py
Invoke-Item .\reports\data_quality_report.xlsx
```

## How it works

| Stage | Script | Purpose |
| --- | --- | --- |
| Profile | `src/profile_datasets.py` | Discover CSVs and inspect row counts, columns, and missing values. |
| Validate | `src/validate_datasets.py` | Check uniqueness, required values, and relationships between CSVs. |
| Reconcile | `src/reconcile_payments.py` | Compare order amounts with successful payments, flag follow-up, and check completed refunds when configured. |
| Export | `src/export_excel.py` | Create an Excel summary with detail sheets for the configured reports. |

The pipeline adds the reconciliation stage when `amount_reconciliation` is present in the JSON. The reconciliation groups successful payments by order and sums them before comparing them with order amounts. For the sample follow-up policy, shipped or delivered orders with no successful payment or a payment shortfall are flagged for review. The refund check groups completed refunds by order and compares the total with successful collections.

## Reports

| File under `reports/` | What it contains |
| --- | --- |
| `validation_report.csv` | One row per validation check. |
| `validation_issues.csv` | Affected records with file, column, data row, and value. |
| `payment_reconciliation.csv` | One row per order with the order amount, successful payments, and the difference. |
| `payment_follow_up.csv` | Orders matching the configured follow-up policy. |
| `refund_reconciliation.csv` | Completed refund totals and net collections per affected order. |
| `data_quality_report.xlsx` | A summary sheet and detail tabs selected from the configuration. |

## Sample findings

These are results from the synthetic e-commerce demo.

| Metric | Result |
| --- | ---: |
| Orders compared | 1,000 |
| Orders with successful payments matching the order amount | 831 |
| Orders with no successful payment | 169 |
| Shipped or delivered orders flagged for follow-up | 54 |
| Orders with completed refunds | 35 |
| Refund exceptions | 0 |

For example, shipped order `ORD0337` was flagged for follow-up. Its payment attempt, `PAY0404`, was pending for INR 14,828.32, so successful collections for that order were INR 0.00. The order ID connects the flag in the workbook to the original payment record.

## Try the rules with library loans

Run this example in a fresh project copy with the same `src/` scripts. Put these CSVs in `data/raw/`.

`books.csv`

```csv
book_id,title
B001,Python Basics
B002,SQL Practice
```

`loans.csv`

```csv
loan_id,book_id
L001,B001
L001,B002
L003,B999
L004,
```

Use this `config/validation_rules.json` in the demo copy.

```json
{
  "unique": [
    {"file": "books.csv", "column": "book_id"},
    {"file": "loans.csv", "column": "loan_id"}
  ],
  "references": [
    {
      "file": "loans.csv",
      "column": "book_id",
      "reference_file": "books.csv",
      "reference_column": "book_id"
    }
  ],
  "required": [
    {"file": "loans.csv", "column": "book_id"}
  ]
}
```

Run `python src/run_pipeline.py` from the demo copy. Expect four checks run, three failed checks, and four issue rows. The duplicate loan ID affects rows 1 and 2. Row 3 has an unknown book ID, and row 4 has a blank book ID.

## Technologies

Python, pandas, NumPy, JSON, and XlsxWriter. See [the data dictionary](documentation/data_dictionary.md) for the e-commerce input columns.
