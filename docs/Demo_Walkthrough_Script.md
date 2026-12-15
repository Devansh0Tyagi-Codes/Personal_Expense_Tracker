# 60-Second Demo Walkthrough Script (Excel Col H: Demo Video Deliverable)

Use this narration & screen-recording sequence to record a crisp 1-minute project demo video:

1. **0:00 – 0:12 | Problem & Architecture (`README.md` & `docs/er_star_schema.png`):**
   - *"Hi, I'm Devansh Tyagi. My HCL Tech Project No. 9 is the Personal Expense Tracker and Budget Dashboard. Raw expense logs often fail due to currency noise, missing categories, duplicates, and negative refunds. Here is our 5-table Star Schema linking `fact_transactions` to `dim_date`, `dim_category`, `dim_account`, and `dim_budget`, backed by both SQLite and Oracle PL/SQL."*
2. **0:12 – 0:25 | Pipeline, Quarantine & SQL Parity (Terminal & `notebooks/Analysis.ipynb`):**
   - Run `python src/01_generate_data.py`, `src/02_clean_data.py`, `src/03_load_sql.py`, and `python tests/test_pipeline.py` showing `73 raw -> 67 clean + 2 duplicates + 4 quarantined` and `8/8 tests PASS`.
   - Scroll through `notebooks/Analysis.ipynb` showing `₹3,44,400` Income, `₹2,28,350` Expenses, `₹1,16,050` Net Savings (`33.70%`), and Tukey `1.5× IQR` rent diagnostics.
3. **0:25 – 0:42 | Interactive Dashboards (`app/streamlit_app.py` & `excel/`):**
   - Run `streamlit run app/streamlit_app.py`, toggle the **Month** and **Payment Channel** sidebar filters, and show how the 4 KPI cards and 3 charts react instantaneously.
   - Briefly show `excel/Personal_Expense_Tracker_Dashboard.xlsx` live `SUMIFS` cross-checks and `oracle/05_plsql_budget_check.sql` flagging `Aug`, `Oct`, and `Dec 2026` as `EXCEEDED`.
4. **0:42 – 0:60 | Insights, SRS & Presentation (`docs/02_SRS.md` & `.pptx`):**
   - Highlight the key finding: **`Shopping` (`Pearson r = 0.930`)** drives all three monthly breaches, while **Sep 2026 (`₹29,800`)** achieved a **46.01%** savings rate. Show the SRS with the live GitHub repository link and the PowerPoint deck.
