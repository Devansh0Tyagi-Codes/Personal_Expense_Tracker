# Final Submission Checklist (HCL Tech Project No. 9)

**Project:** Personal Expense Tracker and Budget Dashboard (`Banking and Finance`)  
**Student:** Devansh Tyagi (`Roll No: 2500320100441` | `B.Tech 2nd Year — CSE-15` | `ABES Engineering College` | `devansh.25b01011314@abes.ac.in`)  
**GitHub Repository:** [https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker](https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker)  
**Live Deployed Web Dashboard:** [https://devansh0tyagi-codes.github.io/Personal_Expense_Tracker/](https://devansh0tyagi-codes.github.io/Personal_Expense_Tracker/)  
**Master 24-Page Report PDF:** [`docs/Personal_Expense_Tracker_Master_Report.pdf`](./docs/Personal_Expense_Tracker_Master_Report.pdf)

---

## 1. HCL Tech 6 Mandatory Requirements
- [x] **Create a Python IPYNB file (`P10`):** [`notebooks/Analysis.ipynb`](./notebooks/Analysis.ipynb) & [`Personal_Expense_Tracker_Analysis.ipynb`](./Personal_Expense_Tracker_Analysis.ipynb) (executed end-to-end with Markdown before every Code cell, inline charts, and exact metrics).
- [x] **Create a separate SRS file (`P3`):** [`docs/02_SRS.md`](./docs/02_SRS.md) & [`docs/02_SRS_Personal_Expense_Tracker.docx`](./docs/02_SRS_Personal_Expense_Tracker.docx) (`FR1–FR14`, `NFR1–NFR8`, Star Schema, Acceptance Criteria).
- [x] **Add the GitHub repository link to the SRS file:** Verified URL `https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker` placed in Cover Table, Section 1.2, and Acceptance Criteria of both Markdown and Word SRS files.
- [x] **Include all details mentioned in the right corner of the Excel file (`Sheet1` Row 10 Cols D–H):**
  - Problem statement & KPI definitions (`docs/01_Synopsis.md`, `reports/kpis.json`, `README.md`)
  - ER / Star-Schema diagram (`docs/er_star_schema.png`, `docs/P7_ER_DrawIO_Guide.md`)
  - Python cleaning script & notebook (`src/01_generate_data.py`, `src/02_clean_data.py`, `notebooks/Analysis.ipynb`)
  - Oracle SQL scripts — DDL, load, queries, views & PL/SQL (`oracle/01_schema.sql` through `05_plsql_budget_check.sql`, `run_all.sql`)
  - Power BI DAX, theme, clean CSVs & 3-page + drill-through guide (`powerbi/`)
  - Data-quality report (`docs/Data_Quality_Report.md`, `data/clean/data_quality_log.csv`, `quarantined_transactions.csv`)
  - Key Test Cases (`TX-AUTO-0001` & `TX-2047` uncategorised, `TX-2033` refund & `TX-9901` negative quarantine, `6` month-end boundary dates verified in `tests/test_pipeline.py`)
  - Insights summary (`docs/03_Report.md`, `notebooks/Analysis.ipynb`), `README.md`, GitHub repository & Demo script (`docs/Demo_Walkthrough_Script.md`)
- [x] **Create a PowerPoint presentation:** [`presentation/Personal_Expense_Tracker_Presentation.pptx`](./presentation/Personal_Expense_Tracker_Presentation.pptx)
- [x] **Upload the code on GitHub:** Published cleanly to `https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker`

---

## 2. Prompt Pack `P1`–`P20` Line-by-Line Verification
- [x] **`P1`–`P2`:** [`docs/01_Synopsis.md`](./docs/01_Synopsis.md)
- [x] **`P3`:** [`docs/02_SRS.md`](./docs/02_SRS.md) & [`docs/02_SRS_Personal_Expense_Tracker.docx`](./docs/02_SRS_Personal_Expense_Tracker.docx)
- [x] **`P4`:** [`src/01_generate_data.py`](./src/01_generate_data.py) (`SEED=2026`, `data/raw/`) + 3 public dataset reviews
- [x] **`P5`:** [`docs/Data_Dictionary.xlsx`](./docs/Data_Dictionary.xlsx), [`docs/data_dictionary.csv`](./docs/data_dictionary.csv), [`docs/P5_Data_Dictionary.md`](./docs/P5_Data_Dictionary.md)
- [x] **`P6`:** [`src/02_clean_data.py`](./src/02_clean_data.py) (`data/clean/`, `data_quality_log.csv`, `quarantined_transactions.csv`)
- [x] **`P7`:** [`sql/schema.sql`](./sql/schema.sql), [`oracle/01_schema.sql`](./oracle/01_schema.sql), [`docs/er_star_schema.png`](./docs/er_star_schema.png), [`docs/P7_ER_DrawIO_Guide.md`](./docs/P7_ER_DrawIO_Guide.md)
- [x] **`P8`:** [`src/03_load_sql.py`](./src/03_load_sql.py), [`sql/queries.sql`](./sql/queries.sql) (`7` queries -> `reports/query_results/`)
- [x] **`P9`:** [`src/04_analysis_charts.py`](./src/04_analysis_charts.py) (`reports/kpis.json` & `4` PNGs)
- [x] **`P10`:** [`notebooks/Analysis.ipynb`](./notebooks/Analysis.ipynb) & [`Personal_Expense_Tracker_Analysis.ipynb`](./Personal_Expense_Tracker_Analysis.ipynb)
- [x] **`P11`:** [`app/streamlit_app.py`](./app/streamlit_app.py)
- [x] **`P12`–`P13`:** [`powerbi/P12_P13_PowerBI_Guide.md`](./powerbi/P12_P13_PowerBI_Guide.md), [`powerbi/dax_measures.dax`](./powerbi/dax_measures.dax), [`powerbi/theme.json`](./powerbi/theme.json), clean CSVs
- [x] **`P14`:** [`excel/Personal_Expense_Tracker_Dashboard.xlsx`](./excel/Personal_Expense_Tracker_Dashboard.xlsx) & [`excel/Excel_PowerQuery_Pivot_Guide.md`](./excel/Excel_PowerQuery_Pivot_Guide.md)
- [x] **`P15`:** [`tests/test_pipeline.py`](./tests/test_pipeline.py) -> `reports/test_results.csv` (`8/8 PASS`)
- [x] **`P16`:** [`README.md`](./README.md)
- [x] **`P17`:** [`docs/03_Report.md`](./docs/03_Report.md) & [`docs/03_Report_Personal_Expense_Tracker.docx`](./docs/03_Report_Personal_Expense_Tracker.docx)
- [x] **`P18`–`P20`:** [`docs/04_Explain_and_Viva.md`](./docs/04_Explain_and_Viva.md) & [`docs/05_Debug_and_Final_Review.md`](./docs/05_Debug_and_Final_Review.md)
