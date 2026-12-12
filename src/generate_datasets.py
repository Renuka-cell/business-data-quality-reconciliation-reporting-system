
import pandas as pd
import numpy as np
import random
from pathlib import Path

# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

random.seed(42)
np.random.seed(42)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw"

RAW_DATA_PATH.mkdir(parents=True, exist_ok=True)

NUMBER_OF_CUSTOMERS = 500
NUMBER_OF_ORDERS = 1000


# --------------------------------------------------
# 2. Customer dataset generation
# --------------------------------------------------

first_names = [
    "Amit", "Priya", "Rahul", "Sneha", "Rohit",
    "Anjali", "Vikas", "Neha", "Karan", "Pooja",
    "Arjun", "Kavita", "Sahil", "Meera", "Riya"
]

last_names = [
    "Sharma", "Patel", "Verma", "Joshi", "Deshmukh",
    "Gupta", "Kulkarni", "Singh", "Reddy", "Shah"
]

cities = [
    "Pune", "Mumbai", "Nagpur", "Nashik",
    "Aurangabad", "Hyderabad", "Bangalore",
    "Delhi", "Jaipur", "Indore"
]

states = [
    "Maharashtra", "Maharashtra", "Maharashtra",
    "Maharashtra", "Maharashtra", "Telangana",
    "Karnataka", "Delhi", "Rajasthan", "Madhya Pradesh"
]

customers = []

for i in range(1, NUMBER_OF_CUSTOMERS + 1):

    first_name = random.choice(first_names)
    last_name = random.choice(last_names)

    customer_name = f"{first_name} {last_name}"

    customer = {
        "Customer_ID": f"CUST{i:04d}",
        "Customer_Name": customer_name,
        "Email": f"customer{i}@example.com",
        "Phone": f"9{random.randint(100000000, 999999999)}",
        "City": random.choice(cities),
        "State": random.choice(states),
        "Registration_Date": pd.Timestamp("2024-01-01")
        + pd.Timedelta(days=random.randint(0, 545))
    }

    customers.append(customer)


customers_df = pd.DataFrame(customers)

customers_df.to_csv(
    RAW_DATA_PATH / "customers.csv",
    index=False
)

print("Customers dataset generated successfully!")


# --------------------------------------------------
# 3. Orders dataset generation
# --------------------------------------------------

orders = []

order_statuses = [
    "Pending",
    "Confirmed",
    "Shipped",
    "Delivered",
    "Cancelled"
]

customer_ids = customers_df["Customer_ID"].tolist()

for i in range(1, NUMBER_OF_ORDERS + 1):

    customer_id = random.choice(customer_ids)

    customer_registration_date = customers_df.loc[
        customers_df["Customer_ID"] == customer_id,
        "Registration_Date"
    ].iloc[0]

    earliest_order_date = max(
        pd.Timestamp("2025-01-01"),
        customer_registration_date
    )

    latest_order_date = pd.Timestamp("2025-12-31")

    available_days = (
        latest_order_date - earliest_order_date
    ).days

    order_date = earliest_order_date + pd.Timedelta(
        days=random.randint(0, available_days)
    )

    order = {
        "Order_ID": f"ORD{i:04d}",
        "Customer_ID": customer_id,
        "Order_Date": order_date,
        "Order_Status": random.choice(order_statuses),
        "Order_Amount": round(
            random.uniform(250, 15000), 2
        )
    }

    orders.append(order)


orders_df = pd.DataFrame(orders)

orders_df.to_csv(
    RAW_DATA_PATH / "orders.csv",
    index=False
)

print("Orders dataset generated successfully!")


# --------------------------------------------------
# 4. Basic verification
# --------------------------------------------------

print("\nCUSTOMERS DATASET")
print(customers_df.head())
print("Total customers:", len(customers_df))

print("\nORDERS DATASET")
print(orders_df.head())
print("Total orders:", len(orders_df))

print("\nFiles saved in:", RAW_DATA_PATH)
