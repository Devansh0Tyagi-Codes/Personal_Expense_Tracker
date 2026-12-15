# P5: Star-Schema Data Dictionary

*(Excel workbook version available at [`docs/Data_Dictionary.xlsx`](./Data_Dictionary.xlsx) and CSV at [`docs/data_dictionary.csv`](./data_dictionary.csv)).*

| Table | Column | Type | Description | Example / Rule |
| :--- | :--- | :--- | :--- | :--- |
| `fact_transactions` | `transaction_id` | `TEXT (PK)` | Unique transaction identifier | `TX-2001 .. TX-2067`, `TX-AUTO-0001`; `NOT NULL`, `UNIQUE` |
| `fact_transactions` | `date_key` | `INTEGER (FK)` | Surrogate calendar integer key | `20260701` (`YYYYMMDD -> dim_date.date_key`) |
| `fact_transactions` | `date` | `TEXT / DATE` | ISO calendar transaction date | `2026-07-01 .. 2026-12-31` |
| `fact_transactions` | `year_month` | `CHAR(7) (FK)` | Calendar month key | `2026-07 .. 2026-12 -> dim_budget.budget_month` |
| `fact_transactions` | `month_name` | `TEXT` | Human-readable month label | `Jul 2026 .. Dec 2026` |
| `fact_transactions` | `type` | `TEXT` | Cashflow direction | `CHECK (type IN ('Income', 'Expense'))` |
| `fact_transactions` | `category_id` | `TEXT (FK)` | Category dimension FK | `CAT-01 .. CAT-12 -> dim_category.category_id` |
| `fact_transactions` | `category` | `TEXT` | Normalized category label | e.g., `Housing & Rent`, `Food & Dining`, `Other Income` |
| `fact_transactions` | `account_id` | `TEXT (FK)` | Payment account FK | `ACC-BANK`, `ACC-UPI`, `ACC-CC`, `ACC-DC` |
| `fact_transactions` | `payment_channel` | `TEXT` | Payment mode / channel | `Bank Transfer`, `UPI Wallet`, `Credit Card`, `Debit Card` |
| `fact_transactions` | `description` | `TEXT` | Transaction memo / merchant note | Trimmed string; drives keyword imputation |
| `fact_transactions` | `amount` | `REAL / NUMBER(12,2)` | Monetary transaction value in INR | `CHECK (amount > 0)`; formatted `₹#,##0.00` |
| `fact_transactions` | `is_recurring` | `TEXT` | Recurring obligation flag | `CHECK (is_recurring IN ('Yes', 'No'))` |
| `dim_date` | `date_key` | `INTEGER (PK)` | Continuous calendar surrogate key | `184` rows (`20260701..20261231`) |
| `dim_date` | `date` | `TEXT (UQ)` | Calendar date string | `2026-07-01 .. 2026-12-31`; Power BI Date column |
| `dim_date` | `is_weekend` | `INTEGER` | Weekend indicator flag | `1 = Sat/Sun`, `0 = Weekday` |
| `dim_date` | `is_month_end` | `INTEGER` | Month-end boundary flag | `1` on `Jul 31, Aug 31, Sep 30, Oct 31, Nov 30, Dec 31` |
| `dim_category` | `category_id` | `TEXT (PK)` | Unique category identifier | `CAT-01 .. CAT-12` |
| `dim_category` | `category_name` | `TEXT (UQ)` | Canonical category name | Title Case; cleaned from raw noise |
| `dim_category` | `spend_nature` | `TEXT` | Cost behavior tier | `Fixed`, `Essential Variable`, `Discretionary`, `Growth & Learning` |
| `dim_account` | `account_id` | `TEXT (PK)` | Unique payment account ID | `ACC-BANK`, `ACC-UPI`, `ACC-CC`, `ACC-DC` |
| `dim_account` | `payment_channel` | `TEXT (UQ)` | Normalized payment channel | `Bank Transfer`, `UPI Wallet`, `Credit Card`, `Debit Card` |
| `dim_budget` | `budget_month` | `CHAR(7) (UQ)` | Target budget month key | `2026-07 .. 2026-12` |
| `dim_budget` | `budget_limit` | `REAL / NUMBER(12,2)` | Monthly spending cap (INR) | `38000.00`; `CHECK (budget_limit > 0)` |
