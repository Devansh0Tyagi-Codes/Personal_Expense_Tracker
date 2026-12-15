# P17: Final Project Report — Personal Expense Tracker and Budget Dashboard

**Author:** Devansh Tyagi (`Roll No: 2500320100441` | `B.Tech 2nd Year — CSE-15` | `ABES Engineering College`)  
**Project Track:** HCL Tech Project No. 9 (`Banking and Finance`)  
**GitHub Repository:** [https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker](https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker)  
**Live Deployed Web Dashboard:** [https://devansh0tyagi-codes.github.io/Personal_Expense_Tracker/](https://devansh0tyagi-codes.github.io/Personal_Expense_Tracker/)  
**Master 24-Page PDF Report:** [`docs/Personal_Expense_Tracker_Master_Report.pdf`](./Personal_Expense_Tracker_Master_Report.pdf)

---

## 1. Abstract
**Personal Expense Tracker and Budget Dashboard** is an end-to-end financial analytics solution built on a 5-table Star Schema across Python (Pandas, NumPy, Matplotlib, Jupyter, Streamlit), SQLite, Oracle SQL/PL-SQL, Excel, and Power BI specifications. Across a deterministic 6-month ledger (`Jul 2026 – Dec 2026`, `73` raw transaction rows → `67` verified facts), the system eliminates currency noise, duplicates, and malformed entries without silent drops, enforces a `₹38,000.00/month` budget ceiling, and reconciles identically to **₹3,44,400.00** Income, **₹2,28,350.00** Expenses, and **₹1,16,050.00** Net Savings (**33.70%** savings rate), passing `8/8` automated pipeline checks.

---

## 2. Problem
Personal expense spreadsheets frequently contain mixed currency symbols (`₹`, `INR`), erratic whitespace and text casing, missing category labels, duplicate entries, and negative or invalid calendar records that corrupt monthly expenditure totals. Without automated budget threshold alerts and cross-tool validation, discretionary overspending triggers monthly budget overruns undetected until after savings targets fail.

---

## 3. Data and Cleaning

- **Source:** Seeded synthetic multi-table ledger (`SEED = 2026` in `src/01_generate_data.py`) spanning `2026-07-01` to `2026-12-31` (`73` raw transaction rows, `12` categories, `4` accounts, `6` monthly budgets).
- **Zero-Silent-Drop Accounting:** `73` raw rows = `67` cleaned rows + `2` exact duplicates removed (`TX-2005`, `TX-2037`) + `4` quarantined invalid rows (`TX-9901` `-850`, `TX-9902` `0`, `TX-9903` `N/A`, `TX-9904` `2026-09-31`).

| Data-Quality Issue | Rule Applied | Rows Affected |
| :--- | :--- | :---: |
| Inconsistent casing/whitespace in `dim_category` | Trim spaces and standardize `category_name` and `category_type` to Title Case | 2 |
| Currency symbols, commas, or extra spaces in amount | Strip `INR`, currency symbols, commas, and whitespace before numeric conversion | 3 |
| Missing or non-numeric amount | Quarantine rows lacking valid numeric amount into `quarantined_transactions.csv` | 1 |
| Non-positive or negative malformed refund amount | Quarantine rows with `amount <= 0` instead of silent drop to protect expense sums | 2 |
| Invalid calendar date (`2026-09-31`) | Quarantine unparseable calendar dates rather than coercing or dropping silently | 1 |
| Inconsistent casing/whitespace in `type` | Trim whitespace and normalize `type` labels to `Income` or `Expense` | 2 |
| Blank or uncategorised expense/refund category | Impute missing categories deterministically via description keyword matching | 3 |
| Inconsistent spacing/casing in transaction `category` | Trim padding and map category labels to canonical `dim_category` values | 2 |
| Missing `transaction_id` on valid transaction | Generate sequential `TX-AUTO-0001` primary key for valid rows lacking an ID | 1 |
| Duplicate `transaction_id` records | Retain first chronological occurrence per `transaction_id` and remove duplicates | 2 |

---

## 4. Design
The warehouse implements a **5-table Star Schema** (`sql/schema.sql` & `oracle/01_schema.sql`) connecting central `fact_transactions` (`67` rows, `CHECK (amount > 0)`) to four `1:*` dimensions:
1. `dim_date` (`184` daily rows with `is_weekend` and `is_month_end` boundary flags)
2. `dim_category` (`12` rows mapping `spend_nature`: `Fixed`, `Essential Variable`, `Discretionary`, `Growth & Learning`, and inflows)
3. `dim_account` (`4` channels: `Bank Transfer`, `Credit Card`, `UPI Wallet`, `Debit Card`)
4. `dim_budget` (`6` monthly caps at `₹38,000.00/month`)

---

## 5. Implementation
- **Python ETL & Charts (`src/01`–`04`):** Generates `data/raw/`, outputs Star-Schema CSVs to `data/clean/`, builds `data/expense_tracker.db`, executes `7` SQL queries (`JOIN`, `GROUP BY`, `CASE`, `LAG()`, `SUM() OVER ()`), exports `reports/kpis.json`, and saves `4` high-DPI charts + `docs/er_star_schema.png`.
- **Oracle SQL & PL/SQL (`oracle/`):** `01_schema.sql`, `02_load_data.sql`, `03_views.sql`, `04_queries.sql`, `05_plsql_budget_check.sql` (`check_monthly_budget` procedure), and `run_all.sql` with `SET DEFINE OFF;`.
- **Notebooks & Dashboards:** Executed `notebooks/Analysis.ipynb` (`P10`), reactive Streamlit app `app/streamlit_app.py` (`P11`), formula-driven Excel workbook `excel/Personal_Expense_Tracker_Dashboard.xlsx` (`P14`), and Power BI DAX/3-page guide (`P12`–`P13`).

---

## 6. Results

### 6.1 Headline KPIs & Monthly Budget Audit (`Jul 2026 – Dec 2026`)
| Month | Monthly Income (INR) | Monthly Expenses (INR) | Net Savings (INR) | Budget Limit (INR) | Variance (INR) | Utilization % | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Jul 2026** | 56,500.00 | 35,800.00 | 20,700.00 | 38,000.00 | +2,200.00 | 94.21% | NEAR LIMIT |
| **Aug 2026** | 52,800.00 | 42,700.00 | 10,100.00 | 38,000.00 | -4,700.00 | 112.37% | **EXCEEDED** |
| **Sep 2026** | 55,200.00 | 29,800.00 | 25,400.00 | 38,000.00 | +8,200.00 | 78.42% | WITHIN BUDGET |
| **Oct 2026** | 61,200.00 | 41,700.00 | 19,500.00 | 38,000.00 | -3,700.00 | 109.74% | **EXCEEDED** |
| **Nov 2026** | 53,800.00 | 34,650.00 | 19,150.00 | 38,000.00 | +3,350.00 | 91.18% | NEAR LIMIT |
| **Dec 2026** | 64,900.00 | 43,700.00 | 21,200.00 | 38,000.00 | -5,700.00 | 115.00% | **EXCEEDED** |
| **6-Month Total** | **3,44,400.00** | **2,28,350.00** | **1,16,050.00** | **2,28,000.00** | **-350.00** | **100.15%** | **33.70% Savings** |

### 6.2 Category & Payment Channel Summary
- **Top Categories:** `Housing & Rent` (`₹81,000.00`, `35.47%`), `Food & Dining` (`₹38,750.00`, `16.97%`), `Shopping` (`₹32,900.00`, `14.41%`), `Utilities & Bills` (`₹20,500.00`, `8.98%`), `Transportation` (`₹17,150.00`, `7.51%`), `Education` (`₹16,250.00`, `7.12%`), `Entertainment` (`₹14,400.00`, `6.31%`), `Healthcare` (`₹7,400.00`, `3.24%`).
- **Payment Channels:** `Bank Transfer` (`₹81,000.00`, `35.47%`, `19` tx), `Credit Card` (`₹65,500.00`, `28.68%`, `15` tx), `UPI Wallet` (`₹64,250.00`, `28.14%`, `26` tx), `Debit Card` (`₹17,600.00`, `7.71%`, `7` tx).

---

## 7. Insights and Recommendations
1. **Shopping Surges Drive Budget Breaches:** Monthly `Shopping` expenditure exhibits **Pearson `r = 0.9302`** with total monthly expenses (`Discretionary` aggregate **`r = 0.9717`**). All three exceeded months (`Aug ₹42,700`, `Oct ₹41,700`, `Dec ₹43,700`) coincided with Shopping spikes of `₹6,900–₹8,500/month`, versus `₹2,350` in compliant `Sep 2026` (`46.01%` savings rate).
2. **Retain Valid Fixed Outliers:** Tukey's `1.5× IQR` test (`Q1 = ₹1,712.50`, `Q3 = ₹5,487.50`, upper fence `₹11,150.00`) flags all `6` monthly `Housing & Rent` transactions (`₹13,500.00` each); retaining them prevents understating core living expenses by `35.47%`.
3. **Recommendations:** Enforce a `₹4,000/month` soft sub-cap on `Shopping`, route recurring bills away from revolving `Credit Card` (`₹65,500` across `15` high-ticket entries), and trigger `check_monthly_budget` on the 20th of every month to curb month-end impulse spending (`5` month-end rows = `₹6,200.00`).

---

## 8. Testing
Automated verification via `tests/test_pipeline.py` passed **`8 / 8` checks** (`reports/test_results.csv`): unique primary keys (`TC-01`), zero nulls (`TC-02`), positive ranges (`TC-03`), `Python == SQL` parity (`TC-04`), 4-dimension FK integrity (`TC-05`), Excel Col-F edge cases & zero silent drops (`TC-06`), Oracle `SET DEFINE OFF;` & PL/SQL checks (`TC-07`), and Streamlit `AppTest` & filter logic (`TC-08`).

---

## 9. Limitations
1. **Synthetic Baseline:** Analysis uses a seeded synthetic ledger (`SEED = 2026`, `N = 6` months) rather than live bank feeds; Pearson `r` measures sample co-movement over 6 months.
2. **Local Database & BI Tools:** Oracle SQL/PL-SQL scripts are verified via static structure checks and SQLite execution because no live Oracle server or Microsoft Power BI Desktop binary is installed on the local environment.

---

## 10. Conclusion
The Personal Expense Tracker and Budget Dashboard demonstrates a fully reconciled, auditable analytics engineering pipeline spanning Python ETL, SQLite/Oracle Star-Schema SQL, interactive Streamlit & Excel dashboards, Power BI specifications, automated testing, and executive reporting.

---

## 11. References
1. GitHub Repository: [https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker](https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker)
2. Software Requirements Specification: [`docs/02_SRS.md`](./02_SRS.md)
3. Public Dataset Benchmarks (`P4`): `tmoganti/personal-finance-expense-analysis` (MIT), `Arif-miad/Indian-Personal-Finance-and-Spending-Habits` (MIT), and `BudgetWise Personal Finance Dataset` (CC0).
