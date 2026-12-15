# Personal Expense Tracker and Budget Dashboard (`Project No. 9`)

**Author:** Devansh Tyagi (`Roll No: 2500320100441` | `B.Tech 2nd Year — CSE-15` | `ABES Engineering College` | `devansh.25b01011314@abes.ac.in`)  
**Domain:** Banking and Finance | **GitHub Repository:** [https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker](https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker)  
**Live Deployed Web Dashboard (GitHub Pages):** [https://devansh0tyagi-codes.github.io/Personal_Expense_Tracker/](https://devansh0tyagi-codes.github.io/Personal_Expense_Tracker/)  
**Master 24-Page Project Report PDF:** [`docs/Personal_Expense_Tracker_Master_Report.pdf`](./docs/Personal_Expense_Tracker_Master_Report.pdf)  
**Separate SRS Document:** [`docs/02_SRS.md`](./docs/02_SRS.md) | [`docs/02_SRS_Personal_Expense_Tracker.docx`](./docs/02_SRS_Personal_Expense_Tracker.docx) | [`docs/02_SRS_Personal_Expense_Tracker.pdf`](./docs/02_SRS_Personal_Expense_Tracker.pdf)  
**Executed Jupyter Notebook:** [`notebooks/Analysis.ipynb`](./notebooks/Analysis.ipynb) | [`Personal_Expense_Tracker_Analysis.ipynb`](./Personal_Expense_Tracker_Analysis.ipynb)  
**PowerPoint Presentation:** [`presentation/Personal_Expense_Tracker_Presentation.pptx`](./presentation/Personal_Expense_Tracker_Presentation.pptx) | [`presentation/Personal_Expense_Tracker_Presentation.pdf`](./presentation/Personal_Expense_Tracker_Presentation.pdf)

---

## 1. Problem Statement (`P1`)
Manual spreadsheets and unintegrated personal expense notes frequently suffer from currency formatting noise, inconsistent casing, uncategorised entries, duplicate rows, and invalid negative or boundary-date records that distort monthly spending totals. Because proactive threshold alerts and structured budget variance tracking are missing during the month, discretionary spikes in non-fixed categories routinely cause monthly budget breaches that go unnoticed until savings fall short. **Personal Expense Tracker and Budget Dashboard** resolves this by uniting a reproducible Python & Pandas Star-Schema pipeline, SQLite/Oracle SQL & PL/SQL budget auditing, interactive Streamlit & Excel dashboards, and Power BI analytics over a single verified ledger.

---

## 2. Verified Key Results (`Jul 2026 – Dec 2026`)

| Metric | Verified Result | Analytical Detail |
| :--- | :--- | :--- |
| **Raw → Cleaned Facts** | **`73` → `67` rows** | `2` duplicates removed (`TX-2005`, `TX-2037`), `4` invalid rows quarantined (`TX-9901`–`TX-9904`), `3` blank categories imputed (`TX-AUTO-0001`, `TX-2047`, `TX-2033`), `1` auto ID assigned |
| **Total Income** | **₹3,44,400.00** | `13` income transactions (`Salary`, `Freelance`, `Investment`, and `Other Income` cashback/refund credits = `₹5,000.00`) |
| **Total Expenses** | **₹2,28,350.00** | `54` expense transactions across `8` normalized categories |
| **Net Savings & Rate** | **₹1,16,050.00 (`33.70%`)** | Highest savings rate achieved in **Sep 2026 (`46.01%` / `₹25,400.00` saved)** |
| **Monthly Budget Compliance** | **`3` Breached / `2` Near Limit / `1` OK** | **Exceeded** `₹38,000` cap in **Aug (`₹42,700`)**, **Oct (`₹41,700`)**, **Dec (`₹43,700`)**; Near Limit in Jul (`94.21%`) & Nov (`91.18%`) |
| **Top Cost & Correlation Drivers** | **`Housing & Rent` (`₹81,000`, `35.47%`)** | Followed by `Food & Dining` (`₹38,750`, `16.97%`) & `Shopping` (`₹32,900`, `14.41%`, **Pearson `r = 0.9302`**; Discretionary **`r = 0.9717`**) |
| **Tukey `1.5× IQR` Outliers** | **Upper Fence = `₹11,150.00`** | `6` recurring monthly `Housing & Rent` rows (`₹13,500.00`) flagged and legitimately retained |
| **Payment Channel Mix** | **Bank / Credit Card / UPI / Debit** | `Bank Transfer` (`35.47%`), `Credit Card` (`28.68%`), `UPI Wallet` (`28.14%`, highest volume `26` tx), `Debit Card` (`7.71%`) |
| **Automated QA Suite (`P15`)** | **`8 / 8` PASS** | Zero `Python == SQL` variance, `100%` FK integrity, Col-F edge cases & Oracle `SET DEFINE OFF;` verified in `reports/test_results.csv` |

---

## 3. Folder Structure Tree (`P16`)

```text
Personal_Expense_Tracker/
├── Personal_Expense_Tracker_Analysis.ipynb     # P10: Executed Jupyter Notebook (root copy)
├── notebooks/Analysis.ipynb                    # P10: Canonical executed Jupyter Notebook
├── app/streamlit_app.py                        # P11: Reactive Streamlit dashboard (4 KPI tiles, 3 charts, filters)
├── src/
│   ├── 01_generate_data.py                     # P4: Deterministic generator (SEED=2026 -> data/raw/)
│   ├── 02_clean_data.py                        # P6: Zero-silent-drop Star-Schema ETL + data_quality_log.csv
│   ├── 03_load_sql.py                          # P8: SQLite DB loader, 7 SQL queries & Oracle insert sync
│   ├── 04_analysis_charts.py                   # P9: KPIs JSON, Tukey IQR, Pearson r, 4 PNG charts & ER diagram
│   ├── 05_generate_workbooks.py                # P5 & P14: Data_Dictionary.xlsx & formula Excel dashboard
│   ├── 06_build_docs_and_pptx.py               # Generates Word SRS/Report (.docx) & 11-slide PowerPoint (.pptx)
│   └── build_notebook.py                       # Programmatic Jupyter Notebook constructor & executor
├── data/
│   ├── raw/                                    # raw_transactions, raw_categories, raw_accounts, raw_budgets
│   ├── clean/                                  # fact_transactions + 4 dim CSVs + quarantine + data_quality_log.csv
│   └── expense_tracker.db                      # SQLite 3 Star-Schema database
├── sql/
│   ├── schema.sql                              # P7: SQLite 5-table DDL + v_monthly_budget_summary + Oracle notes
│   └── queries.sql                             # P8: 7 queries (JOIN, GROUP BY, CASE, LAG(), SUM() OVER ())
├── oracle/                                     # Oracle DDL, load, views, queries & PL/SQL check_monthly_budget
├── excel/
│   ├── Personal_Expense_Tracker_Dashboard.xlsx # P14: Live SUMIFS/COUNTIFS/IF Excel dashboard + native charts
│   └── Excel_PowerQuery_Pivot_Guide.md         # P14: Power Query & PivotTable step-by-step guide
├── powerbi/                                    # P12-P13: Clean CSVs, dax_measures.dax, theme.json & 3-page guide
├── presentation/
│   └── Personal_Expense_Tracker_Presentation.pptx  # HCL Tech executive slide deck
├── docs/
│   ├── 01_Synopsis.md                          # P1-P2: 3-sentence problem, 4 objectives, 6 questions, 6-week plan
│   ├── 02_SRS.md & 02_SRS_Personal_Expense_Tracker.docx  # P3: Separate SRS with GitHub link & FR/NFR tables
│   ├── 03_Report.md & 03_Report_Personal_Expense_Tracker.docx # P17: Comprehensive final report
│   ├── 04_Explain_and_Viva.md                  # P18: Line-by-line code walkthrough & 10 Viva Q&As
│   ├── 05_Debug_and_Final_Review.md            # P19-P20: Debug log & strict evaluator review
│   ├── Data_Dictionary.xlsx & data_dictionary.csv # P5: Complete Star-Schema dictionary
│   ├── Data_Quality_Report.md, P7_ER_DrawIO_Guide.md, Demo_Walkthrough_Script.md
│   └── er_star_schema.png                      # 5-Table Star Schema & Oracle architecture diagram
├── reports/
│   ├── kpis.json, data_quality_log.csv, test_results.csv
│   ├── charts/01..04_*.png                     # P9: Titled analytical PNG charts
│   └── query_results/q1..q7_*.csv              # P8: Exported SQLite query results
├── tests/test_pipeline.py                      # P15: 8 automated verification checks
├── FINAL_SUBMISSION_CHECKLIST.md
├── requirements.txt
└── README.md
```

---

## 4. How to Run in 5 Steps (`P16`)

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Generate Raw Data (`P4`) & Run Audited Cleaning (`P6`):**
   ```bash
   python src/01_generate_data.py
   python src/02_clean_data.py
   ```
3. **Load SQLite Star Schema, Execute 7 SQL Queries (`P8`) & Render KPIs/Charts (`P9`):**
   ```bash
   python src/03_load_sql.py
   python src/04_analysis_charts.py
   ```
4. **Build Excel Workbooks (`P5`, `P14`), Execute Notebook (`P10`) & Run Automated QA (`P15`):**
   ```bash
   python src/05_generate_workbooks.py
   python src/build_notebook.py
   python tests/test_pipeline.py
   ```
5. **Launch Interactive Streamlit Dashboard (`P11`):**
   ```bash
   streamlit run app/streamlit_app.py
   ```

---

## 5. Data Source, Assumptions & AI Usage (`P16`)
- **Data Source:** Deterministic synthetic financial ledger (`SEED = 2026` in `src/01_generate_data.py`) covering `Jul 2026 – Dec 2026` (`73` raw rows → `67` canonical clean transactions), informed by MIT/CC0 public dataset structures reviewed in `docs/Data_Quality_Report.md`.
- **Assumptions:**
  1. Monthly budget target is fixed at **₹38,000.00/month** (`budget_limit > 0`).
  2. Valid cashback/refund entries (`TX-2033`, `TX-2051`) are recorded under `Income / Other Income`; negative/zero/missing/bad-date entries (`TX-9901`–`TX-9904`) are quarantined cleanly in `data/clean/quarantined_transactions.csv`.
  3. Tukey `1.5× IQR` rent outliers (`₹13,500 > ₹11,150`) are genuine fixed monthly obligations and retained.
  4. In a personal finance ledger, `Payment Channel` (`dim_account`) serves as the distribution dimension analogous to `Region`.
- **AI Usage:** AI coding assistance was used constructively to structure boilerplate code, prompt traceability documentation (`P1`–`P20`), SQL dialect notes, and test scaffolding. Every financial total, SQL query export, Excel formula, chart, notebook cell output, and `8/8` QA assertion was executed locally and verified directly against repository data.

---

## 6. Demo Walkthrough & Visual Architecture
- **60-Second Demo Walkthrough Script:** [`docs/Demo_Walkthrough_Script.md`](./docs/Demo_Walkthrough_Script.md)
- **Live Deployed Web Dashboard (GitHub Pages):** [https://devansh0tyagi-codes.github.io/Personal_Expense_Tracker/](https://devansh0tyagi-codes.github.io/Personal_Expense_Tracker/)
- **Interactive Local Apps:** `streamlit run app/streamlit_app.py` | [`excel/Personal_Expense_Tracker_Dashboard.xlsx`](./excel/Personal_Expense_Tracker_Dashboard.xlsx)

### Live Deployed Web Dashboard (`GitHub Pages`)
![Live Web Dashboard Overview](./docs/screenshots/dashboard_overview.png)
![Live Web Dashboard Dark Mode](./docs/screenshots/dashboard_dark_mode.png)

![Star-Schema and Oracle PL/SQL Architecture](./docs/er_star_schema.png)
![Monthly Income vs Expenses](./reports/charts/01_monthly_income_expense_trend.png)
![Category Spend Breakdown](./reports/charts/03_by_category.png)
![Budget Breach Diagnostics](./reports/charts/04_problem_budget_breaches.png)
