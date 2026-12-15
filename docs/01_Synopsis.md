# P1 & P2: Problem Definition, Business Questions & Project Synopsis

**Project Title:** Personal Expense Tracker and Budget Dashboard (`Project No. 9`)  
**Domain:** Banking and Finance / Data Analytics  
**Student:** Devansh Tyagi (`Roll No: 2500320100441` | `B.Tech 2nd Year — CSE-15` | `ABES Engineering College` | `devansh.25b01011314@abes.ac.in`)  
**GitHub Repository:** [https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker](https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker)  
**Live Deployed Dashboard:** [https://devansh0tyagi-codes.github.io/Personal_Expense_Tracker/](https://devansh0tyagi-codes.github.io/Personal_Expense_Tracker/)

---

## Part 1 (`P1`): Problem Statement, Measurable Objectives & Business Questions

### Problem Statement (3 Sentences)
Manual spreadsheets and unintegrated personal expense notes frequently suffer from currency formatting noise, inconsistent casing, uncategorised entries, duplicate rows, and invalid negative or boundary-date records that distort monthly spending totals. Because proactive threshold alerts and structured budget variance tracking are missing during the month, discretionary spikes in non-fixed categories routinely cause monthly budget breaches that go unnoticed until savings fall short. **Personal Expense Tracker and Budget Dashboard** resolves this by uniting a reproducible Python & Pandas Star-Schema pipeline, SQLite/Oracle SQL & PL/SQL budget auditing, interactive Streamlit & Excel dashboards, and Power BI analytics over a single verified ledger.

### 4 Measurable Objectives
1. **100% Data Hygiene & Zero Silent Row Drops:** Clean raw multi-table financial logs (`73` raw rows → `67` verified canonical transactions) via `src/02_clean_data.py`, quarantining `4` invalid entries (`TX-9901`–`TX-9904`) and logging all `10` rules in `data/clean/data_quality_log.csv`.
2. **Zero-Variance Cross-Layer Reconciliation:** Guarantee `0.00 INR` discrepancy across Python (`reports/kpis.json`), SQLite (`sql/queries.sql`), Oracle SQL (`oracle/`), Excel (`SUMIFS`), Streamlit, and Power BI DAX (`₹3,44,400.00` Income, `₹2,28,350.00` Expenses, `₹1,16,050.00` Net Savings, `33.70%` Savings Rate).
3. **Automated PL/SQL & SQL Budget Breach Detection:** Flag every month exceeding the `₹38,000.00` monthly ceiling via SQLite `CASE` queries and Oracle PL/SQL procedure `check_monthly_budget`, isolating breached months (`2026-08`, `2026-10`, `2026-12`) and near-limit months (`2026-07`, `2026-11`).
4. **Edge-Case & Referential Integrity Verification:** Pass `8/8` automated checks in `tests/test_pipeline.py` (`reports/test_results.csv`), covering primary keys, zero nulls, positive ranges, `Python == SQL` parity, Star-Schema foreign keys, uncategorised expense imputation, refund entries, and month-end boundary dates.

### 6 Business Questions Answered
1. What are total income, total expenses, net savings, and savings rate (`%`) across `Jul 2026 – Dec 2026`, and how do monthly expenses shift month-over-month (`LAG()`)?
2. Which months exceed the `₹38,000.00` monthly budget ceiling, which sit near limit (`>= 80%`), and what is the exact INR variance?
3. Which categories consume the largest share of expenditure, contrasting fixed living obligations (`Housing & Rent`, `Utilities & Bills`) against controllable discretionary categories (`Shopping`, `Entertainment`)?
4. How do inflows and expenses distribute across payment channels (`Bank Transfer`, `Credit Card`, `UPI Wallet`, `Debit Card`)?
5. How does the ETL pipeline resolve uncategorised transactions (`TX-AUTO-0001`, `TX-2047`, `TX-2033`), valid cashback refunds (`₹5,000.00`), malformed negative refunds (`TX-9901 = -850`), duplicates (`TX-2005`, `TX-2037`), and month-end boundary dates (`is_month_end = 1`) without silent drops?
6. Which observations exceed Tukey's `1.5× IQR` upper fence (`₹11,150.00`), and how strongly does discretionary `Shopping` co-move with monthly budget overruns (`Pearson r`)?

---

## Part 2 (`P2`): One-Page Project Synopsis

### 1. Problem
Individuals and students struggle to track monthly cashflows when personal transaction records contain messy currency text, blank categories, duplicates, malformed refunds, and isolated spreadsheets without automated budget breach warnings.

### 2. Objectives
Build an auditable, Star-Schema Personal Expense Tracker integrating Python data cleaning & Jupyter analysis, SQLite & Oracle SQL/PL-SQL budget validation, interactive Streamlit & Excel dashboards, and Power BI reporting with `0.00` cross-tool variance.

### 3. Scope (In-Scope / Out-of-Scope)
- **In-Scope:** Public dataset review + seeded synthetic generator (`src/01_generate_data.py`), zero-silent-drop Pandas ETL (`src/02_clean_data.py`), 5-table SQLite Star Schema + 7 queries (`sql/`), Oracle DDL/Load/Views/Queries/PL-SQL (`oracle/`), KPIs & 4 charts (`src/04_analysis_charts.py`), executed Jupyter Notebook (`notebooks/Analysis.ipynb`), Streamlit app (`app/streamlit_app.py`), Excel formula dashboard (`excel/`), Power BI DAX & 3-page layout specs (`powerbi/`), automated tests (`tests/test_pipeline.py`), SRS, Final Report, and PowerPoint presentation.
- **Out-of-Scope:** Live bank/UPI Open-Banking OAuth APIs, multi-user cloud authentication, and predictive ML forecasting.

### 4. Data Source
Deterministic synthetic personal finance ledger (`SEED = 2026` in `src/01_generate_data.py`) spanning `6` months (`2026-07-01` to `2026-12-31`): `raw_transactions.csv` (`73` raw rows with planted defects → `67` canonical clean facts), `raw_categories.csv` (`12` rows), `raw_accounts.csv` (`4` channels), and `raw_budgets.csv` (`6` monthly caps). Reference public datasets (`tmoganti/personal-finance-expense-analysis`, `Arif-miad/Indian-Personal-Finance-and-Spending-Habits`, and `BudgetWise`) are documented in `docs/Data_Quality_Report.md`.

### 5. Tools
Python 3.14 (`pandas`, `numpy`, `matplotlib`, `openpyxl`, `python-docx`, `python-pptx`, `streamlit`, `jupyter`), SQLite 3, Oracle SQL & PL/SQL (`SET DEFINE OFF;`), Microsoft Excel (Power Query, PivotTables, `SUMIFS`), Microsoft Power BI (Star Schema & DAX), and Git / GitHub.

### 6. Deliverables
Problem statement & KPI definitions (`reports/kpis.json`); Separate SRS with GitHub link (`docs/02_SRS.md` & `.docx`); ER & Star-Schema diagram (`docs/er_star_schema.png`); Data Dictionary (`docs/Data_Dictionary.xlsx`); Python cleaning script & executed notebook (`notebooks/Analysis.ipynb`); SQLite & Oracle SQL scripts (`sql/`, `oracle/`); Data-Quality Report (`docs/Data_Quality_Report.md`); Excel Dashboard (`.xlsx`); Streamlit dashboard (`app/streamlit_app.py`); Power BI DAX & 3-page guide (`powerbi/`); Insights & Final Report (`docs/03_Report.md` & `.docx`); PowerPoint slides (`presentation/`); Automated tests (`reports/test_results.csv`); README & GitHub repository; Demo walkthrough script.

### 7. 6-Week Execution Plan

| Week | Phase | Key Activities & Outputs |
| :--- | :--- | :--- |
| **Week 1** | Problem Definition & SRS | Define 3-sentence problem, 4 objectives, 6 business questions (`P1`), synopsis (`P2`), IEEE-830 SRS with FR/NFR tables (`P3`), and Star-Schema design (`P7`). |
| **Week 2** | Raw Dataset & Cleaning ETL | Review 3 public datasets, build `SEED=2026` generator (`data/raw/`), Excel Data Dictionary (`P5`), Pandas cleaner (`data/clean/`), `data_quality_log.csv`, and quarantine file (`P6`). |
| **Week 3** | SQLite & Oracle SQL Layer | Implement `sql/schema.sql`, `src/03_load_sql.py`, 7 analytic SQL queries (`JOIN`, `GROUP BY`, `CASE`, `LAG()`, `SUM() OVER()`), and Oracle DDL/Views/PL-SQL `check_monthly_budget` (`P7`–`P8`). |
| **Week 4** | EDA, Charts & Notebook | Compute `reports/kpis.json`, Tukey `1.5× IQR` & Pearson `r`, render 4 PNG charts (`P9`), and execute `notebooks/Analysis.ipynb` end-to-end (`P10`). |
| **Week 5** | Dashboards & BI Layer | Build `app/streamlit_app.py` (`P11`), formula-driven Excel workbook (`P14`), and Power BI Star-Schema DAX & 3-page report guide (`P12`–`P13`). |
| **Week 6** | QA, Docs, PPTX & GitHub | Execute `tests/test_pipeline.py` → `reports/test_results.csv` (`P15`), finalize README (`P16`), Report (`P17`), Viva Q&A (`P18`), PowerPoint `.pptx`, and upload to GitHub (`P20`). |

### 8. Expected Outcome
An end-to-end financial analytics solution reconciling identically to **₹3,44,400.00** Income, **₹2,28,350.00** Expenses, and **₹1,16,050.00** Net Savings (**33.70%** savings rate), isolating **Aug, Oct, and Dec 2026** budget breaches via SQL/PL-SQL and achieving `8/8` passing verification tests.
