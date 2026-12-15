# P18: Simple Code Walkthrough & 10 Viva Questions with Model Answers

---

## 1. Line-by-Line Walkthrough of Core ETL (`src/02_clean_data.py` & `src/03_load_sql.py`)
1. `raw_tx = pd.read_csv(raw_dir / "raw_transactions.csv", dtype=str)` — Reads raw messy CSV strings without letting Pandas auto-drop formatting characters.
2. `parse_amount_series(df["amount"])` — Uses regex to strip `"INR"`, `"₹"`, `"$"`, commas, and spaces so `"₹6,100"` and `"INR 13,500"` convert cleanly to floats.
3. `invalid_mask = missing_amt_mask | non_positive_mask | bad_date_mask` — Detects missing/non-numeric amounts (`TX-9903`), negative/zero entries (`TX-9901 = -850`, `TX-9902 = 0`), and impossible dates (`TX-9904 = 2026-09-31`).
4. `quarantined.to_csv(clean_dir / "quarantined_transactions.csv")` — Isolates invalid rows with a `quarantine_reason` column so zero rows disappear silently (`P6` compliance).
5. `normalize_category(raw_c, desc, t_type)` — Standardizes messy casing (`"  food & dining "`) and imputes blank categories from description words (`"Pharmacy" -> "Healthcare"`, `"Broadband" -> "Utilities & Bills"`, `"Refund" -> "Other Income"`).
6. `valid_df.drop_duplicates(subset=["transaction_id"], keep="first")` — Eliminates exact repeated rows (`TX-2005`, `TX-2037`).
7. `fact_df.to_csv(clean_dir / "fact_transactions.csv")` — Exports `67` canonical facts linked via FK keys (`date_key`, `category_id`, `account_id`, `year_month`).
8. `load_and_execute_sql()` — Builds `data/expense_tracker.db` from `sql/schema.sql`, enforces `PRAGMA foreign_keys = ON`, runs `Q1..Q7` from `sql/queries.sql` into `reports/query_results/`, and generates `oracle/02_load_data.sql`.

---

## 2. 10 Viva Questions & Model Answers

1. **Q: Why use a 5-table Star Schema instead of one flat Excel/CSV table?**  
   **A:** Separating `fact_transactions` from `dim_date`, `dim_category`, `dim_account`, and `dim_budget` eliminates repeating text attributes, enforces foreign-key integrity, enables month-end boundary filtering (`dim_date[is_month_end]`), and prevents budget double-counting across multiple transactions per month.

2. **Q: How did you satisfy the rule "Do not silently drop rows" during data cleaning?**  
   **A:** Invalid records (`4` rows: negative refund `TX-9901`, zero `TX-9902`, `N/A` amount `TX-9903`, invalid date `TX-9904`) are written to `data/clean/quarantined_transactions.csv` with an explicit `quarantine_reason`, while `data_quality_log.csv` logs every rule's `rows_affected`. Together `67 clean + 2 duplicates + 4 quarantined = 73 raw rows`.

3. **Q: Explain what `LAG()` in Query 3 and `SUM() OVER ()` in Query 4 compute.**  
   **A:** `LAG(monthly_expenses) OVER (ORDER BY budget_month)` fetches the previous month's total expense to calculate month-over-month spending swings (e.g., `+₹11,900` surge from Sep to Oct 2026), whereas `SUM(SUM(f.amount)) OVER ()` divides each category's subtotal by the grand total expense across all categories (`Housing & Rent = 35.47%`).

4. **Q: Why does every Oracle `.sql` file begin with `SET DEFINE OFF;`?**  
   **A:** Category names such as `'Housing & Rent'`, `'Food & Dining'`, and `'Utilities & Bills'` contain `&`. Without `SET DEFINE OFF;`, Oracle SQL*Plus and SQL Developer treat `&Rent` as an interactive substitution variable prompt and stall script execution.

5. **Q: How does Oracle PL/SQL procedure `check_monthly_budget` classify each month?**  
   **A:** It queries `DIM_BUDGET.BUDGET_LIMIT` (`₹38,000.00`) and `FACT_TRANSACTIONS` expenses for `p_month`, then prints `ALERT [EXCEEDED]` when expenses > limit (`Aug`, `Oct`, `Dec`), `CAUTION [NEAR LIMIT]` when utilization >= `80%` (`Jul`, `Nov`), and `OK [WITHIN BUDGET]` otherwise (`Sep`).

6. **Q: What did Tukey's `1.5× IQR` outlier rule find, and why did you keep those rows?**  
   **A:** Across the `54` expense rows (`Q1 = ₹1,712.50`, `Q3 = ₹5,487.50`, `IQR = ₹3,775.00`), the upper fence is `₹11,150.00`. Exactly `6` entries exceed it — the monthly `Housing & Rent` payments (`₹13,500.00` each). Because fixed rent is legitimate (`35.47%` of spend), deleting them would distort real living costs.

7. **Q: Which spending behavior correlates most strongly with monthly budget breaches?**  
   **A:** `Shopping` (`Pearson r = 0.9302`) and total `Discretionary` spending (`r = 0.9717`) move directly with total monthly expenses. All three breached months (`Aug ₹42,700`, `Oct ₹41,700`, `Dec ₹43,700`) had Shopping totals of `₹6,900–₹8,500`, compared to `₹2,350` in `Sep 2026` (`46.01%` savings rate).

8. **Q: How were the three Excel Col-F key test cases verified?**  
   **A:** Automated test `TC-06` in `tests/test_pipeline.py` asserts: (1) uncategorised `TX-AUTO-0001` imputes to `Healthcare` & `TX-2047` to `Utilities & Bills`, (2) valid cashback refund `TX-2033` classifies as `Income / Other Income` while negative refund `TX-9901` is quarantined, and (3) `2026-08-31` vs `2026-09-01` isolate strictly to their respective `year_month` partitions.

9. **Q: How do you prove Python, SQLite, and Excel produce identical totals?**  
   **A:** `TC-04` compares `reports/kpis.json` directly against SQLite `reports/query_results/q1_overall_kpis.csv` and `v_monthly_budget_summary` (`0.00 INR` variance across `₹3,44,400` income and `₹2,28,350` expenses), while `excel/Personal_Expense_Tracker_Dashboard.xlsx` recomputes every number using live `SUMIFS` formulas over `Cleaned Transactions`.

10. **Q: What happens when you filter Month or Payment Channel in `app/streamlit_app.py`?**  
    **A:** `filter_and_compute_kpis()` slices `fact_transactions` and `dim_budget` dynamically via Pandas, updating all `4` KPI metric tiles, the `3` Matplotlib charts, and the filtered transaction table instantaneously.
