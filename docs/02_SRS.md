# Software Requirements Specification (SRS)
## Personal Expense Tracker and Budget Dashboard (`Project No. 9`)

| Attribute | Details |
| :--- | :--- |
| **Project Title** | Personal Expense Tracker and Budget Dashboard (HCL Tech Project No. 9) |
| **Domain** | Banking and Finance / Data Analytics |
| **Prepared By** | **Devansh Tyagi** (`Roll No: 2500320100441` \| `B.Tech 2nd Year — CSE-15` \| `ABES Engineering College`) |
| **Email** | `devansh.25b01011314@abes.ac.in` |
| **GitHub Repository Link** | [https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker](https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker) |
| **Live Deployed Web App** | [https://devansh0tyagi-codes.github.io/Personal_Expense_Tracker/](https://devansh0tyagi-codes.github.io/Personal_Expense_Tracker/) |
| **Master 24-Page Report PDF** | [`docs/Personal_Expense_Tracker_Master_Report.pdf`](./Personal_Expense_Tracker_Master_Report.pdf) |
| **Document Version** | `1.0` (HCL Tech Submission Release) |
| **Word (.docx) Version** | [`docs/02_SRS_Personal_Expense_Tracker.docx`](./02_SRS_Personal_Expense_Tracker.docx) |
| **Jupyter Notebook (.ipynb)** | [`notebooks/Analysis.ipynb`](../notebooks/Analysis.ipynb) |

---

## 1. Introduction

### 1.1 Purpose
This Software Requirements Specification (SRS) defines the functional requirements, non-functional quality metrics, Star-Schema data rules, Excel Project-9 edge-case tests, and acceptance criteria for the **Personal Expense Tracker and Budget Dashboard** built under the HCL Tech `P1`–`P20` Data Analytics framework.

### 1.2 GitHub Repository & Submission Links
- **Official GitHub Repository:** [https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker](https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker)
- **Git Clone Command:** `git clone https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker.git`
- **Live Deployed Web Dashboard (GitHub Pages):** [https://devansh0tyagi-codes.github.io/Personal_Expense_Tracker/](https://devansh0tyagi-codes.github.io/Personal_Expense_Tracker/)

### 1.3 Scope
- **In-Scope:** Reproducible raw dataset generation (`src/01_generate_data.py`, `SEED = 2026`), audited zero-silent-drop Pandas ETL with quarantine file (`src/02_clean_data.py`), 5-table SQLite Star Schema & 7 queries (`sql/`), Oracle DDL/Load/Views/Queries/PL-SQL budget check (`oracle/`), KPI export + Tukey IQR + Pearson `r` + 4 PNG charts (`src/04_analysis_charts.py`), executed Jupyter Notebook (`notebooks/Analysis.ipynb`), interactive Streamlit dashboard (`app/streamlit_app.py`), formula-driven Excel workbook (`excel/Personal_Expense_Tracker_Dashboard.xlsx`), Power BI Star-Schema DAX & 3-page layout guide (`powerbi/`), PowerPoint deck (`presentation/`), and automated QA suite (`tests/test_pipeline.py`).
- **Out-of-Scope:** Live Open-Banking/UPI OAuth integrations, multi-user cloud authentication, and predictive ML forecasting.

---

## 2. Overall Description

### 2.1 User Classes
| User Class | Role & Interactions | Tools Accessed |
| :--- | :--- | :--- |
| **Budgeting End User** | Filters expenses by month, category, and payment channel; inspects savings rate and monthly budget status alerts. | Streamlit (`app/streamlit_app.py`), Excel Dashboard (`excel/`), Web UI (`index.html`) |
| **Data Analyst** | Runs fixed-seed ETL, inspects `data_quality_log.csv` & quarantine records, executes SQL/PL-SQL & Jupyter EDA. | `src/*.py`, `notebooks/Analysis.ipynb`, SQLite, `oracle/*.sql` |
| **Technical Evaluator (HCL Tech / Faculty)** | Audits `P1`–`P20` deliverables, GitHub repository link in SRS, Star Schema, Oracle PL/SQL, `.ipynb`, `.pptx`, and `test_results.csv`. | `docs/`, `presentation/`, `oracle/`, `reports/test_results.csv` |

### 2.2 Assumptions and Constraints
- **Evaluation Period & Currency:** All cashflows cover `2026-07-01` to `2026-12-31` (`6` months, `67` verified transactions) denominated in Indian Rupees (**INR / `₹`**), evaluated against a **`₹38,000.00/month`** budget limit (`₹2,28,000.00` 6-month total).
- **Zero Silent Row Drops & Positive Convention:** Valid transactions enforce `amount > 0`; genuine cashback/refund inflows (`TX-2033 = ₹3,200`, `TX-2051 = ₹1,800`) are classified under `Income / Other Income`. Malformed negative refunds (`TX-9901 = -850`), zero amounts (`TX-9902 = 0`), missing amounts (`TX-9903 = N/A`), and invalid calendar dates (`TX-9904 = 2026-09-31`) are quarantined in `data/clean/quarantined_transactions.csv` rather than silently deleted.
- **SQL & BI Environment Constraints:** SQLite executes locally in Python (`data/expense_tracker.db`) for zero-setup automated verification, while Oracle SQL & PL/SQL scripts in `oracle/` use `SET DEFINE OFF;` (escaping `&` in `'Housing & Rent'`, `'Food & Dining'`, `'Utilities & Bills'`) and `TO_DATE()`. Because Microsoft Power BI Desktop is not installed on the local environment, `powerbi/` supplies verified Star-Schema CSVs, DAX measures, `theme.json`, and step-by-step build instructions without fabricating an unverified binary `.pbix`.

---

## 3. Functional Requirements (`FR1` – `FR14`)

| ID | Requirement | Priority |
| :--- | :--- | :--- |
| **FR1** | `src/01_generate_data.py` shall reproducibly generate `4` raw CSV tables (`raw_transactions.csv`, `raw_categories.csv`, `raw_accounts.csv`, `raw_budgets.csv`) in `data/raw/` using `SEED = 2026` with planted quality defects. | High |
| **FR2** | `src/02_clean_data.py` shall strip currency noise (`₹`, `INR`, commas, spaces), standardize text casing/whitespace, impute blank categories via description keywords (`TX-AUTO-0001 -> Healthcare`, `TX-2047 -> Utilities & Bills`, `TX-2033 -> Other Income`), and deduplicate repeat IDs (`TX-2005`, `TX-2037`). | High |
| **FR3** | Zero-silent-drop governance: invalid/non-positive/bad-date entries (`TX-9901`–`TX-9904`) shall be isolated in `data/clean/quarantined_transactions.csv` with `quarantine_reason`, and every transformation count recorded in `data/clean/data_quality_log.csv` (`issue, rule_applied, rows_affected`). | High |
| **FR4** | Pipeline shall construct a `184`-day continuous calendar table (`dim_date.csv`, `2026-07-01..2026-12-31`) containing `is_weekend` and `is_month_end` boundary flags alongside `dim_category.csv`, `dim_account.csv`, `dim_budget.csv`, and `fact_transactions.csv`. | High |
| **FR5** | `sql/schema.sql` shall define the 5-table SQLite Star Schema with PK, FK, `CHECK` constraints, indexes, `v_monthly_budget_summary` view, and inline `-- ORACLE DIFFERENCE:` documentation. | High |
| **FR6** | `src/03_load_sql.py` shall build `data/expense_tracker.db`, load all `5` cleaned CSVs, run all `7` SQL queries in `sql/queries.sql` (`JOIN`, `GROUP BY`, `CASE`, `LAG()`, `SUM() OVER ()`), and export results to `reports/query_results/`. | High |
| **FR7** | `oracle/*.sql` shall implement Oracle DDL (`01_schema.sql`), synchronized inserts (`02_load_data.sql`), views (`03_views.sql`), queries (`04_queries.sql`), `SET DEFINE OFF;`, and PL/SQL procedure `check_monthly_budget` (`05_plsql_budget_check.sql`) flagging `EXCEEDED`, `NEAR LIMIT`, and `WITHIN BUDGET`. | High |
| **FR8** | `src/04_analysis_charts.py` shall export `reports/kpis.json` (incl. Tukey `1.5× IQR` outlier stats & Shopping Pearson `r`), generate `4` titled PNG charts in `reports/charts/`, and draw `docs/er_star_schema.png`. | High |
| **FR9** | `notebooks/Analysis.ipynb` (mirrored to `Personal_Expense_Tracker_Analysis.ipynb`) shall contain a Markdown explanation before every Code cell, execute end-to-end with inline charts/tables, and conclude with insights citing exact verified numbers. | High |
| **FR10** | `app/streamlit_app.py` shall load `data/clean/` tables, expose sidebar filters (`Month`, `Type`, `Category`, `Payment Channel`), render `4` KPI tiles and `3` filter-reactive charts, and display a data-source caption. | High |
| **FR11** | `docs/Data_Dictionary.xlsx` and `excel/Personal_Expense_Tracker_Dashboard.xlsx` shall document all Star-Schema fields and compute live `SUMIF`/`SUMIFS`/`COUNTIFS`/`IF` cross-check tables with native Excel charts. | Medium |
| **FR12** | `powerbi/` shall provide clean Star-Schema CSVs, `dax_measures.dax` (`8` measures with one-line notes), `theme.json`, and `P12_P13_PowerBI_Guide.md` detailing `dim_date` marking, `1:*` relationships, 3-page visuals, slicers, and `Category Details` drill-through. | High |
| **FR13** | `presentation/Personal_Expense_Tracker_Presentation.pptx` shall present problem statement, Star-Schema architecture, ETL quality audit, SQL/PL-SQL highlights, 4 analytical charts, QA results, and GitHub link. | High |
| **FR14** | `tests/test_pipeline.py` shall verify unique keys, zero nulls, positive ranges, `Python == SQL` parity, FK integrity, Excel Col-F edge cases, Oracle script safety, and Streamlit `AppTest`, saving `reports/test_results.csv`. | High |

---

## 4. Non-Functional Requirements (`NFR1` – `NFR8`)

| ID | Attribute | Non-Functional Requirement | How Measured |
| :--- | :--- | :--- | :--- |
| **NFR1** | Cross-Tool Consistency | Python, SQLite, Oracle SQL scripts, Excel formulas, and Streamlit KPIs must reconcile with zero variance. | Verified by `TC-04` in `reports/test_results.csv` (`₹3,44,400.00` Income, `₹2,28,350.00` Expenses, `₹1,16,050.00` Savings). |
| **NFR2** | Auditability | Zero silent row drops during ETL ingestion and cleaning. | Verified by `TC-06` (`67 clean + 2 dup + 4 quarantine = 73` raw rows logged in `data_quality_log.csv`). |
| **NFR3** | Referential Safety | 100% of fact rows must resolve to valid Primary Keys in all `4` dimensions. | Enforced by SQLite `PRAGMA foreign_keys = ON` and verified by `TC-05`. |
| **NFR4** | Reproducibility | Re-running `src/01` through `src/05` produces identical CSVs, KPIs, and charts. | `SEED = 2026` deterministic generation verified via `unittest`. |
| **NFR5** | Performance | Complete raw generation, ETL, SQL loading, chart plotting, and test suite executes rapidly locally. | Full pipeline & `8/8` tests execute in `< 10 seconds`. |
| **NFR6** | SQL & Data Hygiene | Oracle scripts must prevent `&` substitution variable hangs; invalid dates/negatives must not corrupt aggregates. | Verified by `TC-07` (`SET DEFINE OFF;` across all `6` Oracle `.sql` files). |
| **NFR7** | Portability & Clarity | Pipeline uses standard relative paths (`Path(__file__).resolve()`) and high-contrast accessible charts. | Visual inspection of all generated PNGs, `.xlsx`, `.docx`, and `.pptx` slides. |
| **NFR8** | Submission Traceability | All HCL Tech 6 requirements, Excel Cols E–H, and Prompt Pack `P1`–`P20` artifacts map cleanly to GitHub. | Audited in `FINAL_SUBMISSION_CHECKLIST.md` & `docs/05_Debug_and_Final_Review.md`. |

---

## 5. Data Requirements & Star-Schema Model

![Star-Schema and Oracle PL/SQL ER Architecture](./er_star_schema.png)

- **Fact Table:** `fact_transactions.csv` (`67` rows, `13` columns, `amount > 0`).
- **Dimension Tables:** `dim_date.csv` (`184` rows incl. `is_month_end`), `dim_category.csv` (`12` rows), `dim_account.csv` (`4` rows), `dim_budget.csv` (`6` rows at `₹38,000.00/month`).
- **Dictionary & Logs:** Complete field catalog in [`docs/Data_Dictionary.xlsx`](./Data_Dictionary.xlsx) (`data_dictionary.csv`) and rule audit in [`data/clean/data_quality_log.csv`](../data/clean/data_quality_log.csv).

---

## 6. Measurable Acceptance Criteria
1. **Monthly Totals Match Source (`Excel Col G`):** Python `reports/kpis.json`, SQLite `q1_overall_kpis.csv`, `v_monthly_budget_summary`, and Excel `SUMIFS` all report **₹3,44,400.00** Income, **₹2,28,350.00** Expenses, **₹1,16,050.00** Net Savings (**33.70%**).
2. **Budget Breach Flagged by PL/SQL (`Excel Col G`):** Both SQLite `q2_monthly_budget_audit.csv` and Oracle `check_monthly_budget` flag **`2026-08` (`-₹4,700.00`)**, **`2026-10` (`-₹3,700.00`)**, and **`2026-12` (`-₹5,700.00`)** as `EXCEEDED`, while flagging `2026-07` & `2026-11` as `NEAR LIMIT` and `2026-09` as `WITHIN BUDGET`.
3. **Key Test Cases Verified (`Excel Col F`):** Uncategorised expenses (`TX-AUTO-0001 → Healthcare`, `TX-2047 → Utilities & Bills`), cashback/refund credit (`TX-2033 → Other Income`), negative refund quarantine (`TX-9901 = -850`), and month-end boundaries (`dim_date[is_month_end] = 1`, `2026-08-31` vs `2026-09-01`) all pass `TC-06` (`8/8` PASS in `reports/test_results.csv`).
4. **GitHub Submission Link:** Source code, notebook, SRS, Oracle SQL, Excel workbook, PowerPoint slides, and test logs published at **[https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker](https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker)**.
