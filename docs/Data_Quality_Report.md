# Data Quality & Reconciliation Report (`P4` & `P6`)

**Project:** Personal Expense Tracker and Budget Dashboard (`Project No. 9`)  
**Seeded Raw Source:** `data/raw/raw_transactions.csv` (`SEED = 2026`, `73` raw rows)  
**Cleaned Star-Schema Fact Output:** `data/clean/fact_transactions.csv` (`67` verified rows)  
**Quarantine Audit Output:** `data/clean/quarantined_transactions.csv` (`4` quarantined rows)

---

## 1. Public Dataset Evaluation (`P4`) vs. Deterministic Synthetic Ledger

Before designing the synthetic Star-Schema ledger, three open-license personal finance datasets were evaluated for schema structure and common quality issues:

| Dataset Name | Source / Reference | License | Suitability & Decision |
| :--- | :--- | :--- | :--- |
| **Personal Finance & Expense Analysis** | `tmoganti/personal-finance-expense-analysis` (GitHub) | MIT License | Useful schema for payment methods & weekday flags, but single-user export lacks standardized monthly budget targets. |
| **Indian Personal Finance & Spending Habits** | `Arif-miad/Indian-Personal-Finance-and-Spending-Habits` (GitHub / Kaggle) | MIT License | Strong INR category proportions (`20,000` profiles), but aggregated at demographic profile level rather than daily transaction grain. |
| **BudgetWise Personal Finance Dataset** | Kaggle / Open Synthetic Repository | CC0 Public Domain | Demonstrates real-world noise (mixed currency symbols, typos, missing values); inspired our planted anomalies in `src/01_generate_data.py`. |

**Decision:** Built a deterministic synthetic Star-Schema generator (`SEED = 2026`) modeling `Jul 2026 – Dec 2026` in INR (`₹`) with controlled, auditable edge cases matching Excel Row 10 Col F (`uncategorised expense`, `refund entries`, `month-end boundary dates`).

---

## 2. Raw-to-Clean Row Accounting (Zero Silent Drops)

| Accounting Bucket | Row Count | Transaction IDs & Notes |
| :--- | :---: | :--- |
| **Raw Input Rows (`raw_transactions.csv`)** | **73** | Full raw transaction ledger generated with `SEED = 2026` |
| Exact Duplicates Removed | **-2** | `TX-2005` (`2026-07-12`) and `TX-2037` (`2026-10-09`) repeated entries removed |
| Quarantined Invalid Rows (`quarantined_transactions.csv`) | **-4** | `TX-9901` (`-850` negative refund), `TX-9902` (`0` amount), `TX-9903` (`N/A` amount), `TX-9904` (`2026-09-31` invalid date) |
| **Canonical Cleaned Fact Rows (`fact_transactions.csv`)** | **67** | `13` Income inflows (`₹3,44,400.00`) + `54` Expense outflows (`₹2,28,350.00`) |

**Reconciliation Check:** `67 + 2 + 4 = 73` (`100%` raw row accountability; `0` silent drops).

---

## 3. Data Quality Rules Logged (`data/clean/data_quality_log.csv`)

| Issue | Rule Applied (One-Line Explanation) | Rows Affected |
| :--- | :--- | :---: |
| Inconsistent casing/whitespace in `dim_category` | Trim spaces and standardize `category_name` and `category_type` to canonical Title Case. | 2 |
| Currency symbols, commas, or extra spaces in amount | Strip INR, currency symbols, commas, and whitespace before numeric conversion. | 3 |
| Missing or non-numeric amount | Quarantine rows lacking valid numeric amount into `quarantined_transactions.csv`. | 1 |
| Non-positive or negative malformed refund amount | Quarantine rows with `amount <= 0` instead of silent drop to protect expense sums. | 2 |
| Invalid calendar date (e.g., `2026-09-31`) | Quarantine unparseable calendar dates rather than coercing or dropping silently. | 1 |
| Inconsistent casing/whitespace in transaction type | Trim whitespace and normalize `type` labels to `Income` or `Expense`. | 2 |
| Blank or uncategorised expense/refund category | Impute missing categories deterministically using description keyword matching. | 3 |
| Inconsistent spacing/casing in transaction category | Trim padding and map category labels to canonical `dim_category` values. | 2 |
| Missing `transaction_id` on valid transaction | Generate sequential `TX-AUTO-0001` style primary key for valid rows lacking an ID. | 1 |
| Duplicate `transaction_id` records | Retain first chronological occurrence per `transaction_id` and remove exact duplicates. | 2 |

---

## 4. Tukey `1.5× IQR` Outlier Audit (Expense Entries, `N = 54`)
- **Q1 (25th percentile):** `₹1,712.50` | **Q3 (75th percentile):** `₹5,487.50` | **IQR:** `₹3,775.00`
- **Upper Fence (`Q3 + 1.5 × IQR`):** **`₹11,150.00`**
- **Flagged Rows (`6` rows):** All `6` monthly `Housing & Rent` payments (`₹13,500.00` each). Because apartment rent is a known recurring fixed obligation (`35.47%` of total expenditure), all `6` entries are verified legitimate and retained.
