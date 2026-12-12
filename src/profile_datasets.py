
import pandas as pd
from pathlib import Path
import json

# --------------------------------------------------
# 1. Project configuration
# --------------------------------------------------

'''PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw"

datasets = {
    "Customers": "customers.csv",
    "Orders": "orders.csv",
    "Payments": "payments.csv",
    "Refunds": "refunds.csv"
}'''

raw_dir = Path(__file__).resolve().parents[1] / "data" / "raw"

datasets = {
    path.stem: path.name
    for path in sorted(raw_dir.glob("*.csv"))
    if path.is_file()
}

if not datasets:
    raise SystemExit(f"No CSV files found in {raw_dir}")


# --------------------------------------------------
# 2. Load and profile each dataset
# --------------------------------------------------

for dataset_name, file_name in datasets.items():

    print("\n" + "=" * 65)
    print(f"DATASET: {dataset_name.upper()}")
    print("=" * 65)

    file_path = raw_dir / file_name
    df = pd.read_csv(file_path)

    # Basic information
    print("\n1. Dataset Shape")
    print("Rows:", df.shape[0])
    print("Columns:", df.shape[1])

    # Column information
    print("\n2. Column Information")

    column_info = pd.DataFrame({
        "Data Type": df.dtypes.astype(str),
        "Missing Values": df.isnull().sum(),
        "Unique Values": df.nunique()
    })

    print(column_info.to_string())

    # Duplicate records
    print("\n3. Duplicate Records")
    print("Total duplicate rows:", df.duplicated().sum())

    # Numerical summary
    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    if len(numeric_columns) > 0:
        print("\n4. Numerical Summary")
        print(df[numeric_columns].describe().round(2).to_string())

    # Categorical value distributions
    categorical_columns = df.select_dtypes(
        include="str"
    ).columns

    print("\n5. Categorical Value Distributions")

    for column in categorical_columns:

        if df[column].nunique() <= 10:
            print(f"\n{column}:")
            print(df[column].value_counts().to_string())

print("\n" + "=" * 65)
print("DATASET PROFILING COMPLETED!")
print("=" * 65)
