# P19 & P20: Engineering Debug Log & Strict Evaluator Final Review

---

## Part 1 (`P19`): Real Debugging Log (Errors Encountered & Fixed During Build)

### 1. Bug 1 — `KeyError: 'year_month'` During Jupyter Notebook Execution (`nbclient`)
- **Command Run:** `python src/build_notebook.py`
- **Error:** `KeyError: 'year_month'` at `sql_monthly["year_month"]` inside Cell 7.
- **Root Cause (Simple Words):** The DataFrame `sql_monthly` was loaded from SQLite view `v_monthly_budget_summary`, whose month column is named `budget_month` (matching `dim_budget`), whereas `fact_transactions` uses `year_month`.
- **Fix:** Updated Cell 7 in `src/build_notebook.py` to `.reindex(sql_monthly["budget_month"], fill_value=0.0)` and re-executed the full notebook cleanly with exit code `0`.

### 2. Bug 2 — PowerShell `₹` Console Mojibake in CSV Audit Log & Streamlit `use_container_width` Deprecation
- **Command Run:** `Get-Content data\clean\data_quality_log.csv` & `python tests\test_pipeline.py`
- **Error / Warning:** PowerShell 5.1 rendered `₹` inside CSV prose as `â‚¹` under default ANSI codepage, and Streamlit 1.68 emitted `Please replace use_container_width with width` deprecation warnings during `AppTest`.
- **Root Cause:** Non-ASCII `₹` symbols inside plain CSV text fields misrender in Excel/Windows ANSI tools, and `use_container_width=True` was deprecated in favor of `width="stretch"`.
- **Fix:** Replaced `₹` inside `data_quality_log.csv` rule descriptions with clean ASCII `"INR, currency symbols"`, and updated `st.dataframe(..., width="stretch")` in `app/streamlit_app.py`, eliminating all deprecation warnings in `TC-08`.

### 3. Bug 3 — Chart 1 Label Overlap & ER Arrow Collision (Visual Inspection)
- **Inspection Method:** Visual review of `reports/charts/01_monthly_income_expense_trend.png` and `docs/er_star_schema.png`.
- **Root Cause:** On `Jul 2026` (`35.8k`), the bar top label collided slightly with the horizontal `38,000` dashed budget line, and the `1:*` label on the `dim_account -> fact_transactions` arrow touched the green border.
- **Fix:** Added a conditional label placement in `src/04_analysis_charts.py` placing labels cleanly inside near-ceiling bars (`35.80k`, `34.65k`) and nudged the `1:*` text coordinates into clear whitespace; re-verified both PNGs visually.

---

## Part 2 (`P20`): Strict Final Evaluator Review (`Must Submit` & HCL Checklist)

| Audit Category | Required Item | Status & Evidence |
| :--- | :--- | :--- |
| **HCL Requirement 1** | Python `.ipynb` file (`P10`) | **PASS** — `notebooks/Analysis.ipynb` & `Personal_Expense_Tracker_Analysis.ipynb` executed end-to-end with Markdown before every Code cell. |
| **HCL Requirement 2** | Separate SRS file (`P3`) | **PASS** — `docs/02_SRS.md` & `docs/02_SRS_Personal_Expense_Tracker.docx` (`FR1–FR14`, `NFR1–NFR8`, Acceptance Criteria). |
| **HCL Requirement 3** | Excel Right-Corner Cols E–H Deliverables | **PASS** — Problem & KPIs, ER/Star-Schema diagram (`docs/er_star_schema.png`), Python cleaner & notebook, Oracle DDL/Load/Views/Queries/PL-SQL (`oracle/`), Power BI DAX & 3-page guide (`powerbi/`), Data-Quality report, Insights, README, Demo script. |
| **HCL Requirement 4** | PowerPoint Presentation (`.pptx`) | **PASS** — `presentation/Personal_Expense_Tracker_Presentation.pptx` (visually verified slides with charts & KPIs). |
| **HCL Requirement 5** | Upload Code to GitHub | **PASS** — Pushed cleanly to `https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker`. |
| **HCL Requirement 6** | GitHub Link inside SRS | **PASS** — Repository URL included on Cover Table, Section 1.2, and Acceptance Criteria in `docs/02_SRS.md` & `.docx`. |
| **Prompt Pack `P1–P20`** | Complete `P1`–`P20` coverage | **PASS** — `P1/P2` (`01_Synopsis.md`), `P4` (`01_generate_data.py`), `P5` (`Data_Dictionary.xlsx`), `P6` (`02_clean_data.py`), `P7` (`schema.sql`), `P8` (`03_load_sql.py`, `queries.sql`), `P9` (`04_analysis_charts.py`), `P11` (`streamlit_app.py`), `P12/P13` (`powerbi/`), `P14` (`excel/`), `P15` (`test_pipeline.py` -> `8/8 PASS`), `P16` (`README.md`), `P17` (`03_Report.md` & `.docx`), `P18–P20` (`04_Explain_and_Viva.md`, `05_Debug_and_Final_Review.md`). |
| **Transparency Note** | Power BI Desktop & Live Oracle DB | **NOTED HONESTLY** — Neither Power BI Desktop nor a live Oracle DB server is installed locally; therefore `powerbi/` supplies verified CSVs, DAX, theme & instructions rather than a fabricated binary `.pbix`, and `oracle/` SQL is validated via static checks (`TC-07`) and SQLite parity (`TC-04`). |
