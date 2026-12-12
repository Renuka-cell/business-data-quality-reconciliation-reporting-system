
# Data Dictionary
## Business Data Quality, Reconciliation & Automated Reporting System

All datasets in this project contain synthetic data created for analytical and educational purposes.

## 1. Customers Dataset

File: customers.csv

Grain: One record per customer.

| Column | Expected Data Type | Description | Key |
|---|---|---|---|
| Customer_ID | String | Unique customer identifier | Primary Key |
| Customer_Name | String | Customer's full name | |
| Email | String | Customer's email address | |
| Phone | String | Customer's contact number | |
| City | String | Customer's city | |
| State | String | Customer's state | |
| Registration_Date | Date | Date the customer registered | |

## 2. Orders Dataset

File: orders.csv

Grain: One record per order.

| Column | Expected Data Type | Description | Key |
|---|---|---|---|
| Order_ID | String | Unique order identifier | Primary Key |
| Customer_ID | String | Customer who placed the order | Foreign Key |
| Order_Date | Date | Date the order was placed | |
| Order_Status | String | Current order status | |
| Order_Amount | Decimal | Total amount of the order | |

Order statuses: Pending, Confirmed, Shipped, Delivered, Cancelled.

## 3. Payments Dataset

File: payments.csv

Grain: One record per payment attempt.

| Column | Expected Data Type | Description | Key |
|---|---|---|---|
| Payment_ID | String | Unique payment transaction identifier | Primary Key |
| Order_ID | String | Related order identifier | Foreign Key |
| Payment_Date | Date | Date of the payment attempt | |
| Payment_Amount | Decimal | Amount attempted for payment | |
| Payment_Method | String | Method used for payment | |
| Payment_Status | String | Result of the payment attempt | |

Payment methods: UPI, Card, Net Banking, Cash, Wallet.

Payment statuses: Successful, Failed, Pending.

## 4. Refunds Dataset

File: refunds.csv

Grain: One record per refund transaction.

| Column | Expected Data Type | Description | Key |
|---|---|---|---|
| Refund_ID | String | Unique refund identifier | Primary Key |
| Order_ID | String | Related order identifier | Foreign Key |
| Refund_Date | Date | Date of the refund transaction | |
| Refund_Amount | Decimal | Amount requested or processed for refund | |
| Refund_Status | String | Current refund status | |
| Refund_Reason | String | Reason for the refund | |

Refund statuses: Completed, Pending, Rejected, Failed.

## 5. Dataset Relationships

- Customers.Customer_ID → Orders.Customer_ID
- Orders.Order_ID → Payments.Order_ID
- Orders.Order_ID → Refunds.Order_ID

Relationship types:

- Customers to Orders: One-to-Many
- Orders to Payments: One-to-Many
- Orders to Refunds: One-to-Many

## 6. Important Data Handling Rules

1. Preserve original raw datasets.
2. Store IDs and phone numbers as strings.
3. Convert date columns into proper date types during processing.
4. Do not count failed or pending payments as successful collections.
5. Count only completed refunds as completed refund amounts.
6. Aggregate payment and refund transactions before joining them to orders.
7. Investigate inconsistencies rather than silently deleting records.
