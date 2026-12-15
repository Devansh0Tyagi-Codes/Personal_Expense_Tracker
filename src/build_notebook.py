"""P10: Programmatically construct and execute `notebooks/Analysis.ipynb`.

Strictly enforces a Markdown cell before every Code cell explaining what and why,
renders live Pandas tables, SQLite parity queries, Tukey 1.5x IQR diagnostics,
Pearson correlation, and 4 inline Matplotlib figures, and concludes with
data-driven insights & recommendations citing exact verified numbers.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent
NB_PATH = PROJECT_ROOT / "notebooks" / "Analysis.ipynb"
ROOT_NB_PATH = PROJECT_ROOT / "Personal_Expense_Tracker_Analysis.ipynb"


def build_and_execute_notebook(nb_path: Path = NB_PATH) -> Path:
    """Create notebooks/Analysis.ipynb, execute every cell, and mirror to root."""
    nb = nbf.v4.new_notebook()
    cells = []

    def md(text: str) -> None:
        cells.append(nbf.v4.new_markdown_cell(text.strip()))

    def code(src: str) -> None:
        cells.append(nbf.v4.new_code_cell(src.strip()))

    # 1. Title & Setup
    md(
        """
# Personal Expense Tracker and Budget Dashboard — Analytical Notebook (`P10`)

**Project No.:** 9 (`Banking and Finance`) | **Student:** Devansh Tyagi (`Roll No: 2500320100441` | `CSE-15` | `ABES Engineering College`)  
**GitHub Repository:** [https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker](https://github.com/Devansh0Tyagi-Codes/Personal_Expense_Tracker)  
**Live Deployed Dashboard:** [https://devansh0tyagi-codes.github.io/Personal_Expense_Tracker/](https://devansh0tyagi-codes.github.io/Personal_Expense_Tracker/)

### What & Why — Environment & Dataset Paths
First, we configure the project root directory, import `pandas`, `numpy`, `sqlite3`, and `matplotlib`, and verify the exact locations of our raw (`data/raw/`), cleaned Star-Schema (`data/clean/`), and SQLite database (`data/expense_tracker.db`) artifacts so every number in this notebook matches our automated pipeline.
"""
    )
    code(
        """
import json
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PROJECT_ROOT = Path.cwd()
if not (PROJECT_ROOT / "data").exists() and (PROJECT_ROOT.parent / "data").exists():
    PROJECT_ROOT = PROJECT_ROOT.parent

RAW_DIR = PROJECT_ROOT / "data" / "raw"
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
DB_PATH = PROJECT_ROOT / "data" / "expense_tracker.db"
REPORTS_DIR = PROJECT_ROOT / "reports"

pd.set_option("display.max_columns", 20)
pd.set_option("display.width", 140)
print(f"Project Root: {PROJECT_ROOT}")
print(f"SQLite DB exists: {DB_PATH.exists()}")
"""
    )

    # 2. Raw Ingestion & Data Quality Audit
    md(
        """
### What & Why — Raw Ledger Inspection & Zero-Silent-Drop Quality Audit (`P4` & `P6`)
Before analyzing trends, we load `data/raw/raw_transactions.csv` alongside `data/clean/data_quality_log.csv` and `data/clean/quarantined_transactions.csv`. Auditing raw vs. cleaned row counts guarantees zero silent row drops: duplicates (`TX-2005`, `TX-2037`) and malformed entries (`TX-9901..TX-9904`) are explicitly accounted for.
"""
    )
    code(
        """
raw_tx = pd.read_csv(RAW_DIR / "raw_transactions.csv")
fact_tx = pd.read_csv(CLEAN_DIR / "fact_transactions.csv")
dq_log = pd.read_csv(CLEAN_DIR / "data_quality_log.csv")
quarantine = pd.read_csv(CLEAN_DIR / "quarantined_transactions.csv")

print(f"Raw transactions loaded : {len(raw_tx)}")
print(f"Cleaned fact rows       : {len(fact_tx)}")
print(f"Quarantined invalid rows: {len(quarantine)}")
print("\\n--- Data Quality Audit Log ---")
display(dq_log)
print("\\n--- Quarantined Rows (Zero Silent Drops) ---")
display(quarantine[["transaction_id", "date", "category", "amount", "quarantine_reason"]])
"""
    )

    # 3. Star Schema Dimensions & Edge-Case Verification
    md(
        """
### What & Why — Star-Schema Dimension Integrity & Edge-Case Checks
We load `dim_date`, `dim_category`, `dim_account`, and `dim_budget` to verify foreign-key coverage, inspect the imputed uncategorised records (`TX-AUTO-0001` Healthcare, `TX-2047` Utilities & Bills, `TX-2033` Other Income refund credit), and confirm `dim_date[is_month_end]` correctly isolates month-end boundary dates (`2026-07-31` through `2026-12-31`).
"""
    )
    code(
        """
dim_date = pd.read_csv(CLEAN_DIR / "dim_date.csv")
dim_cat = pd.read_csv(CLEAN_DIR / "dim_category.csv")
dim_acc = pd.read_csv(CLEAN_DIR / "dim_account.csv")
dim_budget = pd.read_csv(CLEAN_DIR / "dim_budget.csv")

fact_enriched = fact_tx.merge(dim_date[["date_key", "is_weekend", "is_month_end"]], on="date_key", how="left")
fact_enriched = fact_enriched.merge(dim_cat[["category_id", "spend_nature"]], on="category_id", how="left")

print(f"dim_date rows: {len(dim_date)} | Month-end days flagged: {int(dim_date['is_month_end'].sum())}")
print("Month-End Boundary Transactions:")
display(fact_enriched[fact_enriched["is_month_end"] == 1][["transaction_id", "date", "type", "category", "amount", "description"]])
"""
    )

    # 4. Headline KPIs & SQLite Reconciliation
    md(
        """
### What & Why — Headline Financial KPIs & SQLite Star-Schema Reconciliation (`P8`)
To confirm zero discrepancy between Python Pandas calculations and SQLite Star-Schema queries (`v_monthly_budget_summary`), we compute overall cashflow metrics directly in Pandas and cross-check them against `data/expense_tracker.db`.
"""
    )
    code(
        """
py_income = float(fact_tx.loc[fact_tx["type"] == "Income", "amount"].sum())
py_expense = float(fact_tx.loc[fact_tx["type"] == "Expense", "amount"].sum())
py_savings = py_income - py_expense
py_sav_rate = round((py_savings / py_income) * 100.0, 2)

with sqlite3.connect(DB_PATH) as conn:
    sql_monthly = pd.read_sql_query("SELECT * FROM v_monthly_budget_summary;", conn)
    sql_kpis = pd.read_sql_query(
        \"\"\"
        SELECT
            ROUND(SUM(CASE WHEN type = 'Income'  THEN amount ELSE 0 END), 2) AS sql_income,
            ROUND(SUM(CASE WHEN type = 'Expense' THEN amount ELSE 0 END), 2) AS sql_expenses,
            ROUND(SUM(CASE WHEN type = 'Income'  THEN amount ELSE -amount END), 2) AS sql_savings
        FROM fact_transactions;
        \"\"\",
        conn,
    )

assert round(py_income, 2) == float(sql_kpis.loc[0, "sql_income"])
assert round(py_expense, 2) == float(sql_kpis.loc[0, "sql_expenses"])
assert round(py_savings, 2) == float(sql_kpis.loc[0, "sql_savings"])

print(f"Verified Income   : INR {py_income:,.2f}")
print(f"Verified Expenses : INR {py_expense:,.2f}")
print(f"Verified Savings  : INR {py_savings:,.2f} ({py_sav_rate:.2f}%)")
print("Python == SQLite Parity Verified: 0.00 INR variance\\n")
display(sql_monthly)
"""
    )

    # 5. Visualization 1: Monthly Income vs Expense Trend
    md(
        """
### What & Why — Monthly Income, Expenses & Budget Ceiling Trend
Plotting monthly inflows and outflows against the fixed `INR 38,000.00` monthly budget ceiling immediately highlights compliance vs. budget breaches across the 6-month evaluation period (`Jul 2026 – Dec 2026`).
"""
    )
    code(
        """
fig, ax = plt.subplots(figsize=(9.2, 4.8), dpi=140)
x = np.arange(len(sql_monthly))
w = 0.36
ax.bar(x - w / 2, sql_monthly["monthly_income"], width=w, color="#15803D", label="Monthly Income (INR)")
exp_colors = ["#DC2626" if s == "EXCEEDED" else "#2563EB" for s in sql_monthly["budget_status"]]
ax.bar(x + w / 2, sql_monthly["monthly_expenses"], width=w, color=exp_colors, label="Monthly Expenses (INR)")
ax.axhline(38000.0, color="#D97706", linestyle="--", linewidth=2.0, label="Budget Ceiling (INR 38,000)")
ax.plot(x + w / 2, sql_monthly["monthly_expenses"], color="#0F172A", marker="o", linewidth=1.6, label="Expense Trend")
ax.set_xticks(x)
ax.set_xticklabels(sql_monthly["month_name"])
ax.set_ylabel("Amount (INR)")
ax.set_title("Monthly Income vs. Expenses Against INR 38,000 Budget Limit", fontweight="bold")
ax.grid(axis="y", linestyle=":", alpha=0.5)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.legend(loc="upper left", ncol=2, fontsize=8.5)
plt.tight_layout()
plt.show()
"""
    )

    # 6. Category & Channel Breakdown + Chart
    md(
        """
### What & Why — Category Composition & Payment Channel Distribution
Understanding *where* money goes (`dim_category`) and *how* payments flow (`dim_account`) isolates structural fixed costs from controllable discretionary categories and highlights channel-specific habits (Credit Card vs. UPI Wallet vs. Bank Transfer).
"""
    )
    code(
        """
exp_df = fact_enriched[fact_enriched["type"] == "Expense"].copy()
cat_summary = (
    exp_df.groupby(["category", "spend_nature"], as_index=False)
    .agg(tx_count=("transaction_id", "count"), total_spend=("amount", "sum"))
    .sort_values("total_spend", ascending=False)
)
cat_summary["share_pct"] = (cat_summary["total_spend"] / py_expense * 100.0).round(2)

ch_summary = (
    exp_df.groupby("payment_channel", as_index=False)
    .agg(tx_count=("transaction_id", "count"), total_expense=("amount", "sum"))
    .sort_values("total_expense", ascending=False)
)
ch_summary["share_pct"] = (ch_summary["total_expense"] / py_expense * 100.0).round(2)

display(cat_summary)
display(ch_summary)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.6), dpi=140)
cat_asc = cat_summary.sort_values("total_spend", ascending=True)
ax1.barh(cat_asc["category"], cat_asc["total_spend"], color="#2563EB")
for i, (_, r) in enumerate(cat_asc.iterrows()):
    ax1.text(r["total_spend"] + 900, i, f"{r['share_pct']:.1f}%", va="center", fontsize=8.5, fontweight="bold")
ax1.set_xlim(0, 98000)
ax1.set_title("Expense Spend by Category (INR)", fontweight="bold")
ax1.set_xlabel("Total Spend (INR)")
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

ch_asc = ch_summary.sort_values("total_expense", ascending=True)
ax2.barh(ch_asc["payment_channel"], ch_asc["total_expense"], color="#0D9488")
for i, (_, r) in enumerate(ch_asc.iterrows()):
    ax2.text(r["total_expense"] + 900, i, f"INR {r['total_expense']:,.0f} ({r['tx_count']} tx)", va="center", fontsize=8.5, fontweight="bold")
ax2.set_xlim(0, 108000)
ax2.set_title("Spending by Payment Channel", fontweight="bold")
ax2.set_xlabel("Total Expense Outflow (INR)")
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
plt.tight_layout()
plt.show()
"""
    )

    # 7. Tukey 1.5x IQR Outlier Audit & Pearson Correlation
    md(
        """
### What & Why — Tukey `1.5× IQR` Outlier Detection & Discretionary Driver Correlation
We apply Tukey's `1.5× IQR` rule to all 54 individual expense entries to verify whether large amounts represent corrupt spikes or legitimate recurring commitments, and compute Pearson's `r` correlation between monthly discretionary categories (`Shopping` and total `Discretionary`) and monthly expense totals.
"""
    )
    code(
        """
q1 = float(exp_df["amount"].quantile(0.25))
q3 = float(exp_df["amount"].quantile(0.75))
iqr = q3 - q1
upper_fence = q3 + 1.5 * iqr
outliers = exp_df[exp_df["amount"] > upper_fence][["transaction_id", "date", "category", "description", "amount"]]

shop_m = exp_df[exp_df["category"] == "Shopping"].groupby("year_month")["amount"].sum().reindex(sql_monthly["budget_month"], fill_value=0.0)
disc_m = exp_df[exp_df["spend_nature"] == "Discretionary"].groupby("year_month")["amount"].sum().reindex(sql_monthly["budget_month"], fill_value=0.0)
r_shop = float(np.corrcoef(shop_m.values, sql_monthly["monthly_expenses"].values)[0, 1])
r_disc = float(np.corrcoef(disc_m.values, sql_monthly["monthly_expenses"].values)[0, 1])

print(f"Tukey IQR Stats -> Q1 = INR {q1:,.2f}, Q3 = INR {q3:,.2f}, IQR = INR {iqr:,.2f}, Upper Fence = INR {upper_fence:,.2f}")
print(f"Outlier rows flagged (> INR {upper_fence:,.2f}): {len(outliers)} (retained as genuine fixed monthly rent)")
display(outliers)
print(f"Pearson r (Shopping vs Monthly Expense)      : {r_shop:.4f}")
print(f"Pearson r (Discretionary vs Monthly Expense) : {r_disc:.4f}")

fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=140)
cols = ["#DC2626" if s == "EXCEEDED" else "#15803D" for s in sql_monthly["budget_status"]]
ax.scatter(shop_m.values, sql_monthly["monthly_expenses"].values, s=105, color=cols, edgecolor="#0F172A", zorder=4)
slope, intercept = np.polyfit(shop_m.values, sql_monthly["monthly_expenses"].values, 1)
xs = np.linspace(shop_m.min() - 400, shop_m.max() + 400, 50)
ax.plot(xs, slope * xs + intercept, color="#2563EB", linestyle="--", label=f"Linear Fit (r = {r_shop:.3f})")
ax.axhline(38000, color="#D97706", linestyle=":", label="INR 38,000 Ceiling")
for lbl, sx, sy in zip(sql_monthly["month_name"], shop_m.values, sql_monthly["monthly_expenses"].values):
    ax.annotate(lbl.split()[0], (sx, sy), textcoords="offset points", xytext=(6, 5), fontsize=8.5, fontweight="bold")
ax.set_xlabel("Monthly Shopping Spend (INR)")
ax.set_ylabel("Total Monthly Expenses (INR)")
ax.set_title("Shopping Surge Co-Movement with Budget Overruns", fontweight="bold")
ax.legend()
ax.grid(True, linestyle=":", alpha=0.5)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
plt.show()
"""
    )

    # 8. Final Insights & Recommendations
    md(
        """
### Key Analytical Insights & Actionable Recommendations (`P10`)

1. **Overall Cashflow & Savings Health:** Across **Jul 2026 – Dec 2026** (`67` cleaned canonical transactions out of `73` raw rows), total verified income reached **INR 3,44,400.00** against **INR 2,28,350.00** in expenses, generating **INR 1,16,050.00** in cumulative net savings (**33.70%** savings rate).
2. **Three-Tier Budget Compliance (`INR 38,000.00/month` ceiling):**
   - **Breached Months (`3` of `6`):** **August 2026** (`INR 42,700.00`, `-INR 4,700.00`), **October 2026** (`INR 41,700.00`, `-INR 3,700.00`), and **December 2026** (`INR 43,700.00`, `-INR 5,700.00` peak spend).
   - **Near-Limit Months (`2` of `6`):** **July 2026** (`INR 35,800.00`, `94.21%`) and **November 2026** (`INR 34,650.00`, `91.18%`).
   - **Within Budget (`1` of `6`):** **September 2026** achieved the lowest spending (`INR 29,800.00`, `78.42%` utilization) and highest monthly savings rate (**46.01%** / `INR 25,400.00` saved).
3. **Structural Cost Dominance vs. Discretionary Trigger:** **Housing & Rent** (`INR 81,000.00`, **35.47%**) and **Food & Dining** (`INR 38,750.00`, **16.97%**) account for over half (**52.44%**) of total expenditure. Tukey's `1.5× IQR` test (`upper fence = INR 11,150.00`) flagged the `6` monthly `Housing & Rent` entries (`INR 13,500.00` each) as statistical outliers, which are legitimately retained as fixed living commitments. Meanwhile, **Shopping** (`INR 32,900.00`, **14.41%**) and overall **Discretionary** spend (`INR 47,300.00`, **20.71%**) exhibit strong positive co-movement with total monthly spending (**Pearson `r = 0.9302`** for Shopping, **`r = 0.9717`** for Discretionary).
4. **Channel & Data Hygiene Recommendations:**
   - **Cap Credit Card Discretionary Outflows:** **Credit Card** accounted for **INR 65,500.00 (28.68%)** across just `15` transactions (`INR 4,366.67` average ticket) vs. **UPI Wallet** at **INR 64,250.00 (28.14%)** across `26` frequent transactions. Setting a **INR 4,000/month soft sub-cap** on Shopping (`Shopping` exceeded `INR 6,900` in all 3 breached months) would eliminate all three monthly budget overruns and save ~**INR 14,100** over 6 months.
   - **Automate Mid-Month PL/SQL Alerts:** Running `oracle/05_plsql_budget_check.sql` (`check_monthly_budget`) on the 20th of every month flags `NEAR LIMIT` (`>= 80%`) early enough to curb month-end shopping impulses (`TX-2022`, `TX-2044`).
"""
    )

    nb["cells"] = cells
    nb_path.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(nb, nb_path)

    client = NotebookClient(nb, timeout=120, kernel_name="python3", resources={"metadata": {"path": str(PROJECT_ROOT)}})
    client.execute()
    nbf.write(nb, nb_path)
    shutil.copy2(nb_path, ROOT_NB_PATH)
    return nb_path


if __name__ == "__main__":
    out = build_and_execute_notebook()
    print(f"Executed Jupyter Notebook saved to {out} and mirrored to {ROOT_NB_PATH}.")
