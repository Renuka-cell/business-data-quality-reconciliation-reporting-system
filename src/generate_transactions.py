
import pandas as pd
import random
from pathlib import Path

# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

random.seed(42)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw"

orders_df = pd.read_csv(
    RAW_DATA_PATH / "orders.csv",
    parse_dates=["Order_Date"]
)

NUMBER_OF_EXTRA_ATTEMPTS = 200
NUMBER_OF_REFUNDS = 150


# --------------------------------------------------
# 2. Payment dataset generation
# --------------------------------------------------

payments = []
payment_counter = 1

# Select 200 orders that will have payment retries.
retry_order_ids = set(
    random.sample(
        orders_df["Order_ID"].tolist(),
        NUMBER_OF_EXTRA_ATTEMPTS
    )
)

for _, order in orders_df.iterrows():

    order_id = order["Order_ID"]
    order_amount = float(order["Order_Amount"])
    order_date = order["Order_Date"]

    if order_id in retry_order_ids:

        # First attempt: Failed
        first_payment_date = order_date + pd.Timedelta(
            days=random.randint(0, 2)
        )

        payments.append({
            "Payment_ID": f"PAY{payment_counter:04d}",
            "Order_ID": order_id,
            "Payment_Date": first_payment_date,
            "Payment_Amount": order_amount,
            "Payment_Method": random.choice([
                "UPI", "Card", "Net Banking", "Cash", "Wallet"
            ]),
            "Payment_Status": "Failed"
        })

        payment_counter += 1

        # Second attempt: Successful
        second_payment_date = first_payment_date + pd.Timedelta(
            days=random.randint(1, 3)
        )

        payments.append({
            "Payment_ID": f"PAY{payment_counter:04d}",
            "Order_ID": order_id,
            "Payment_Date": second_payment_date,
            "Payment_Amount": order_amount,
            "Payment_Method": random.choice([
                "UPI", "Card", "Net Banking", "Cash", "Wallet"
            ]),
            "Payment_Status": "Successful"
        })

        payment_counter += 1

    else:

        # Generate one payment attempt for the remaining orders.
        payment_status = random.choices(
            ["Successful", "Failed", "Pending"],
            weights=[78, 12, 10],
            k=1
        )[0]

        payment_date = order_date + pd.Timedelta(
            days=random.randint(0, 3)
        )

        payments.append({
            "Payment_ID": f"PAY{payment_counter:04d}",
            "Order_ID": order_id,
            "Payment_Date": payment_date,
            "Payment_Amount": order_amount,
            "Payment_Method": random.choice([
                "UPI", "Card", "Net Banking", "Cash", "Wallet"
            ]),
            "Payment_Status": payment_status
        })

        payment_counter += 1


payments_df = pd.DataFrame(payments)

payments_df.to_csv(
    RAW_DATA_PATH / "payments.csv",
    index=False
)

print("Payments dataset generated successfully!")


# --------------------------------------------------
# 3. Refund dataset generation
# --------------------------------------------------

# Identify orders with at least one successful payment.
successful_payments = payments_df[
    payments_df["Payment_Status"] == "Successful"
].copy()

# Select 150 eligible orders for refunds.
eligible_orders = successful_payments[
    "Order_ID"
].drop_duplicates().tolist()

selected_refund_orders = random.sample(
    eligible_orders,
    NUMBER_OF_REFUNDS
)

refunds = []

refund_statuses = [
    "Completed",
    "Pending",
    "Rejected",
    "Failed"
]

refund_reasons = [
    "Damaged product",
    "Wrong product delivered",
    "Order cancellation",
    "Customer request",
    "Product quality issue",
    "Partial refund"
]

for i, order_id in enumerate(selected_refund_orders, start=1):

    # Find the successful payment for this order.
    successful_order_payments = successful_payments[
        successful_payments["Order_ID"] == order_id
    ]

    # Use the latest successful payment date.
    payment_record = successful_order_payments.sort_values(
        "Payment_Date"
    ).iloc[-1]

    payment_amount = float(payment_record["Payment_Amount"])
    payment_date = payment_record["Payment_Date"]

    # Generate a refund amount between 10% and 100%
    # of the successful payment amount.
    refund_amount = round(
        payment_amount * random.uniform(0.10, 1.00),
        2
    )

    refund_date = payment_date + pd.Timedelta(
        days=random.randint(1, 30)
    )

    refund = {
        "Refund_ID": f"REF{i:04d}",
        "Order_ID": order_id,
        "Refund_Date": refund_date,
        "Refund_Amount": refund_amount,
        "Refund_Status": random.choice(refund_statuses),
        "Refund_Reason": random.choice(refund_reasons)
    }

    refunds.append(refund)


refunds_df = pd.DataFrame(refunds)

refunds_df.to_csv(
    RAW_DATA_PATH / "refunds.csv",
    index=False
)

print("Refunds dataset generated successfully!")


# --------------------------------------------------
# 4. Display dataset summaries
# --------------------------------------------------

print("\nPAYMENTS DATASET")
print(payments_df.head().to_string(index=False))
print("Total payment records:", len(payments_df))

print("\nPayment status summary:")
print(payments_df["Payment_Status"].value_counts())

print("\nREFUNDS DATASET")
print(refunds_df.head().to_string(index=False))
print("Total refund records:", len(refunds_df))

print("\nRefund status summary:")
print(refunds_df["Refund_Status"].value_counts())

print("\nAll transaction files saved in:", RAW_DATA_PATH)
