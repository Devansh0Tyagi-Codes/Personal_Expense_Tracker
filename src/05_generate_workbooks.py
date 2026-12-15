"""P5 & P14: Generate Excel Data Dictionary (`docs/Data_Dictionary.xlsx`) and
interactive formula-driven Excel Dashboard (`excel/Personal_Expense_Tracker_Dashboard.xlsx`).
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import List, Tuple

import openpyxl
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
DOCS_DIR = PROJECT_ROOT / "docs"
EXCEL_DIR = PROJECT_ROOT / "excel"

NAVY_FILL = PatternFill("solid", fgColor="0F172A")
EMERALD_FILL = PatternFill("solid", fgColor="15803D")
SUB_FILL = PatternFill("solid", fgColor="E2E8F0")
ALT_FILL = PatternFill("solid", fgColor="F8FAFC")
WARN_FILL = PatternFill("solid", fgColor="FEE2E2")
OK_FILL = PatternFill("solid", fgColor="DCFCE7")
HDR_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
TITLE_FONT = Font(name="Calibri", size=15, bold=True, color="0F172A")
BOLD_FONT = Font(name="Calibri", size=10.5, bold=True, color="0F172A")
REG_FONT = Font(name="Calibri", size=10.5, color="1E293B")
THIN_SIDE = Side(style="thin", color="CBD5E1")
GRID_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)

DATA_DICTIONARY_ROWS: List[Tuple[str, str, str, str, str]] = [
    ("fact_transactions", "transaction_id", "TEXT (PK)", "Unique transaction identifier", "TX-2001 .. TX-2067, TX-AUTO-0001; NOT NULL, UNIQUE"),
    ("fact_transactions", "date_key", "INTEGER (FK)", "Surrogate calendar integer key", "20260701 (YYYYMMDD -> dim_date.date_key)"),
    ("fact_transactions", "date", "TEXT / DATE", "ISO calendar transaction date", "2026-07-01 .. 2026-12-31"),
    ("fact_transactions", "year_month", "CHAR(7) (FK)", "Calendar month key", "2026-07 .. 2026-12 -> dim_budget.budget_month"),
    ("fact_transactions", "month_name", "TEXT", "Human-readable month label", "Jul 2026 .. Dec 2026"),
    ("fact_transactions", "type", "TEXT", "Cashflow direction", "CHECK IN ('Income', 'Expense')"),
    ("fact_transactions", "category_id", "TEXT (FK)", "Category dimension foreign key", "CAT-01 .. CAT-12 -> dim_category.category_id"),
    ("fact_transactions", "category", "TEXT", "Normalized category label", "e.g., Housing & Rent, Food & Dining, Other Income"),
    ("fact_transactions", "account_id", "TEXT (FK)", "Payment account foreign key", "ACC-BANK, ACC-UPI, ACC-CC, ACC-DC -> dim_account"),
    ("fact_transactions", "payment_channel", "TEXT", "Payment mode / channel", "Bank Transfer, UPI Wallet, Credit Card, Debit Card"),
    ("fact_transactions", "description", "TEXT", "Transaction memo / merchant note", "Trimmed string; used for keyword imputation"),
    ("fact_transactions", "amount", "REAL / NUMBER(12,2)", "Monetary transaction value in INR", "CHECK (amount > 0); formatted ₹#,##0.00"),
    ("fact_transactions", "is_recurring", "TEXT", "Recurring obligation flag", "CHECK IN ('Yes', 'No')"),
    ("dim_date", "date_key", "INTEGER (PK)", "Continuous calendar surrogate key", "184 rows (20260701..20261231)"),
    ("dim_date", "date", "TEXT (UQ)", "Calendar date string", "2026-07-01 .. 2026-12-31; Power BI Date column"),
    ("dim_date", "year", "INTEGER", "4-digit calendar year", "2026"),
    ("dim_date", "quarter", "TEXT", "Calendar quarter label", "Q3, Q4"),
    ("dim_date", "month_num", "INTEGER", "Numeric month (1-12)", "7 .. 12"),
    ("dim_date", "year_month", "CHAR(7)", "Sortable month key", "2026-07 .. 2026-12 (Sort By Column target)"),
    ("dim_date", "month_name", "TEXT", "Display month label", "Jul 2026 .. Dec 2026"),
    ("dim_date", "day_of_week", "TEXT", "3-letter weekday abbreviation", "Mon .. Sun"),
    ("dim_date", "is_weekend", "INTEGER", "Weekend indicator flag", "1 = Sat/Sun, 0 = Weekday"),
    ("dim_date", "is_month_end", "INTEGER", "Month-end boundary flag", "1 on Jul 31, Aug 31, Sep 30, Oct 31, Nov 30, Dec 31"),
    ("dim_category", "category_id", "TEXT (PK)", "Unique category identifier", "CAT-01 .. CAT-12"),
    ("dim_category", "category_name", "TEXT (UQ)", "Canonical category name", "Title Case; cleaned from raw whitespace/casing"),
    ("dim_category", "category_type", "TEXT", "Income or Expense classification", "Income | Expense"),
    ("dim_category", "spend_nature", "TEXT", "Cost behavior tier", "Fixed, Essential Variable, Discretionary, Growth & Learning"),
    ("dim_account", "account_id", "TEXT (PK)", "Unique payment account ID", "ACC-BANK, ACC-UPI, ACC-CC, ACC-DC"),
    ("dim_account", "account_name", "TEXT", "Bank or wallet product name", "HDFC Savings (NEFT/IMPS), PhonePe / GPay UPI, etc."),
    ("dim_account", "payment_channel", "TEXT (UQ)", "Normalized channel category", "Bank Transfer, UPI Wallet, Credit Card, Debit Card"),
    ("dim_account", "status", "TEXT", "Account operational status", "Active | Inactive"),
    ("dim_budget", "budget_id", "INTEGER (PK)", "Budget row sequence ID", "1 .. 6"),
    ("dim_budget", "budget_month", "CHAR(7) (UQ)", "Target month key", "2026-07 .. 2026-12"),
    ("dim_budget", "month_name", "TEXT", "Display month label", "Jul 2026 .. Dec 2026"),
    ("dim_budget", "budget_limit", "REAL / NUMBER(12,2)", "Monthly spending ceiling (INR)", "38000.00; CHECK (budget_limit > 0)"),
    ("data_quality_log", "issue", "TEXT", "Detected raw data anomaly", "10 explicit quality checks logged"),
    ("data_quality_log", "rule_applied", "TEXT", "Deterministic remediation rule", "One-line explanation per rule"),
    ("data_quality_log", "rows_affected", "INTEGER", "Row count impacted by rule", ">= 0"),
    ("quarantined_transactions", "quarantine_reason", "TEXT", "Explicit exclusion cause", "Negative refund, zero amount, N/A amount, invalid date"),
]


def style_header_row(ws, row_idx: int, col_count: int, fill=NAVY_FILL) -> None:
    for c in range(1, col_count + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = fill
        cell.font = HDR_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = GRID_BORDER
    ws.row_dimensions[row_idx].height = 24


def auto_fit_columns(ws, max_width: int = 44) -> None:
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = 0
        for cell in col:
            val = "" if cell.value is None else str(cell.value)
            if val.startswith("="):
                val = "INR 123,456.00"
            max_len = max(max_len, max(len(line) for line in val.splitlines()) if val else 0)
        ws.column_dimensions[col_letter].width = min(max(max_len + 4, 12), max_width)


def build_data_dictionary() -> Path:
    """Create docs/Data_Dictionary.xlsx and docs/data_dictionary.csv (Prompt Pack P5)."""
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = DOCS_DIR / "data_dictionary.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["table", "column", "type", "description", "example_rule"])
        w.writerows(DATA_DICTIONARY_ROWS)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Data Dictionary"
    ws["A1"] = "Personal Expense Tracker & Budget Dashboard — Star-Schema Data Dictionary (P5)"
    ws["A1"].font = TITLE_FONT
    ws.merge_cells("A1:E1")
    ws["A2"] = "Author: Devansh Tyagi | Covers Cleaned Star-Schema Tables, Data Quality Log & Quarantine Schema"
    ws["A2"].font = Font(name="Calibri", size=10, italic=True, color="475569")
    ws.merge_cells("A2:E2")

    headers = ["Table", "Column", "Type", "Description", "Example / Validation Rule"]
    for idx, h in enumerate(headers, start=1):
        ws.cell(row=4, column=idx, value=h)
    style_header_row(ws, 4, 5)

    for r_idx, row_vals in enumerate(DATA_DICTIONARY_ROWS, start=5):
        for c_idx, val in enumerate(row_vals, start=1):
            cell = ws.cell(row=r_idx, column=c_idx, value=val)
            cell.font = BOLD_FONT if c_idx in (1, 2) else REG_FONT
            cell.border = GRID_BORDER
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            if r_idx % 2 == 1:
                cell.fill = ALT_FILL

    ws.freeze_panes = "A5"
    auto_fit_columns(ws, max_width=52)
    xlsx_path = DOCS_DIR / "Data_Dictionary.xlsx"
    wb.save(xlsx_path)
    return xlsx_path


def build_excel_dashboard() -> Path:
    """Create excel/Personal_Expense_Tracker_Dashboard.xlsx with live SUMIFS/COUNTIFS formulas & charts."""
    EXCEL_DIR.mkdir(parents=True, exist_ok=True)
    fact = pd.read_csv(CLEAN_DIR / "fact_transactions.csv")
    dim_budget = pd.read_csv(CLEAN_DIR / "dim_budget.csv")
    dim_cat = pd.read_csv(CLEAN_DIR / "dim_category.csv")
    dim_acc = pd.read_csv(CLEAN_DIR / "dim_account.csv")
    dq_log = pd.read_csv(CLEAN_DIR / "data_quality_log.csv")

    wb = openpyxl.Workbook()
    ws_dash = wb.active
    ws_dash.title = "Executive Dashboard"
    ws_tx = wb.create_sheet("Cleaned Transactions")
    ws_dq = wb.create_sheet("Data Quality Log")

    # --- Sheet 2: Cleaned Transactions ---
    tx_cols = ["transaction_id", "date", "year_month", "month_name", "type", "category", "payment_channel", "description", "amount", "is_recurring"]
    for c_idx, col_name in enumerate(tx_cols, start=1):
        ws_tx.cell(row=1, column=c_idx, value=col_name)
    style_header_row(ws_tx, 1, len(tx_cols))

    for r_idx, (_, row) in enumerate(fact[tx_cols].iterrows(), start=2):
        for c_idx, col_name in enumerate(tx_cols, start=1):
            val = row[col_name]
            cell = ws_tx.cell(row=r_idx, column=c_idx, value=float(val) if col_name == "amount" else val)
            cell.font = REG_FONT
            cell.border = GRID_BORDER
            if col_name == "amount":
                cell.number_format = "₹#,##0.00"
            if r_idx % 2 == 0:
                cell.fill = ALT_FILL
    ws_tx.freeze_panes = "A2"
    ws_tx.auto_filter.ref = f"A1:J{len(fact) + 1}"
    auto_fit_columns(ws_tx, max_width=40)

    # --- Sheet 3: Data Quality Log ---
    for c_idx, col_name in enumerate(["issue", "rule_applied", "rows_affected"], start=1):
        ws_dq.cell(row=1, column=c_idx, value=col_name)
    style_header_row(ws_dq, 1, 3)
    for r_idx, (_, row) in enumerate(dq_log.iterrows(), start=2):
        ws_dq.cell(row=r_idx, column=1, value=row["issue"]).border = GRID_BORDER
        ws_dq.cell(row=r_idx, column=2, value=row["rule_applied"]).border = GRID_BORDER
        c3 = ws_dq.cell(row=r_idx, column=3, value=int(row["rows_affected"]))
        c3.border = GRID_BORDER
        c3.alignment = Alignment(horizontal="center")
    auto_fit_columns(ws_dq, max_width=65)

    # --- Sheet 1: Executive Dashboard (Live Excel Formulas) ---
    ws_dash["A1"] = "Personal Expense Tracker & Budget Dashboard (Excel Analytics Route — P14)"
    ws_dash["A1"].font = TITLE_FONT
    ws_dash.merge_cells("A1:I1")
    ws_dash["A2"] = "All KPIs & summary tables below use live SUMIF / SUMIFS / COUNTIFS / IF formulas referencing 'Cleaned Transactions'."
    ws_dash["A2"].font = Font(name="Calibri", size=10, italic=True, color="475569")
    ws_dash.merge_cells("A2:I2")

    last_tx_row = len(fact) + 1
    tx_range_type = f"'Cleaned Transactions'!$E$2:$E${last_tx_row}"
    tx_range_amt = f"'Cleaned Transactions'!$I$2:$I${last_tx_row}"
    tx_range_ym = f"'Cleaned Transactions'!$C$2:$C${last_tx_row}"
    tx_range_cat = f"'Cleaned Transactions'!$F$2:$F${last_tx_row}"
    tx_range_ch = f"'Cleaned Transactions'!$G$2:$G${last_tx_row}"

    # KPI Strip (Rows 4-5)
    kpi_defs = [
        ("A", "Total Income (INR)", f'=SUMIF({tx_range_type},"Income",{tx_range_amt})', "₹#,##0.00"),
        ("C", "Total Expenses (INR)", f'=SUMIF({tx_range_type},"Expense",{tx_range_amt})', "₹#,##0.00"),
        ("E", "Net Savings (INR)", "=A5-C5", "₹#,##0.00"),
        ("G", "Savings Rate (%)", "=IF(A5>0,E5/A5,0)", "0.00%"),
        ("I", "6-Month Budget Cap", "=SUM(F9:F14)", "₹#,##0.00"),
    ]
    for col_ltr, lbl, formula, num_fmt in kpi_defs:
        hdr = ws_dash[f"{col_ltr}4"]
        hdr.value = lbl
        hdr.fill = EMERALD_FILL
        hdr.font = HDR_FONT
        hdr.alignment = Alignment(horizontal="center")
        hdr.border = GRID_BORDER
        val_cell = ws_dash[f"{col_ltr}5"]
        val_cell.value = formula
        val_cell.font = Font(name="Calibri", size=12, bold=True, color="0F172A")
        val_cell.number_format = num_fmt
        val_cell.alignment = Alignment(horizontal="center")
        val_cell.border = GRID_BORDER
        val_cell.fill = SUB_FILL

    # Table 1: Monthly Budget Compliance (Rows 8-15)
    ws_dash["A7"] = "1. Monthly Cashflow & Budget Breach Audit"
    ws_dash["A7"].font = BOLD_FONT
    m_headers = ["Year-Month", "Month", "Income (INR)", "Expenses (INR)", "Net Savings (INR)", "Budget Limit", "Variance (INR)", "Utilization %", "Budget Status"]
    for idx, h in enumerate(m_headers, start=1):
        ws_dash.cell(row=8, column=idx, value=h)
    style_header_row(ws_dash, 8, len(m_headers))

    for idx, (_, brow) in enumerate(dim_budget.sort_values("budget_month").iterrows(), start=9):
        ws_dash.cell(row=idx, column=1, value=brow["budget_month"]).border = GRID_BORDER
        ws_dash.cell(row=idx, column=2, value=brow["month_name"]).border = GRID_BORDER
        c_inc = ws_dash.cell(row=idx, column=3, value=f'=SUMIFS({tx_range_amt},{tx_range_ym},A{idx},{tx_range_type},"Income")')
        c_exp = ws_dash.cell(row=idx, column=4, value=f'=SUMIFS({tx_range_amt},{tx_range_ym},A{idx},{tx_range_type},"Expense")')
        c_sav = ws_dash.cell(row=idx, column=5, value=f"=C{idx}-D{idx}")
        c_lim = ws_dash.cell(row=idx, column=6, value=float(brow["budget_limit"]))
        c_var = ws_dash.cell(row=idx, column=7, value=f"=F{idx}-D{idx}")
        c_utl = ws_dash.cell(row=idx, column=8, value=f"=D{idx}/F{idx}")
        c_sts = ws_dash.cell(row=idx, column=9, value=f'=IF(D{idx}>F{idx},"EXCEEDED",IF(H{idx}>=0.8,"NEAR LIMIT","WITHIN BUDGET"))')
        for cell in (c_inc, c_exp, c_sav, c_lim, c_var):
            cell.number_format = "₹#,##0.00"
            cell.border = GRID_BORDER
        c_utl.number_format = "0.00%"
        c_utl.border = GRID_BORDER
        c_sts.border = GRID_BORDER
        c_sts.font = BOLD_FONT
        c_sts.alignment = Alignment(horizontal="center")

    # Totals row at Row 15
    ws_dash.cell(row=15, column=1, value="TOTAL").font = BOLD_FONT
    ws_dash.cell(row=15, column=2, value="6 Months").font = BOLD_FONT
    for col_i, fmt in [(3, "₹#,##0.00"), (4, "₹#,##0.00"), (5, "₹#,##0.00"), (6, "₹#,##0.00"), (7, "₹#,##0.00")]:
        ltr = get_column_letter(col_i)
        c = ws_dash.cell(row=15, column=col_i, value=f"=SUM({ltr}9:{ltr}14)")
        c.font = BOLD_FONT
        c.number_format = fmt
        c.border = GRID_BORDER
    c_tot_utl = ws_dash.cell(row=15, column=8, value="=D15/F15")
    c_tot_utl.font = BOLD_FONT
    c_tot_utl.number_format = "0.00%"
    c_tot_utl.border = GRID_BORDER
    ws_dash.cell(row=15, column=9, value='=IF(D15>F15,"EXCEEDED","WITHIN BUDGET")').border = GRID_BORDER

    # Table 2: Category Expense Summary (Rows 18-27, Cols A-E)
    ws_dash["A17"] = "2. Category Expense Breakdown (SUMIFS Cross-Check)"
    ws_dash["A17"].font = BOLD_FONT
    c_headers = ["Category", "Spend Nature", "Tx Count", "Total Spend (INR)", "Share %"]
    for idx, h in enumerate(c_headers, start=1):
        ws_dash.cell(row=18, column=idx, value=h)
    style_header_row(ws_dash, 18, 5)

    exp_cats = dim_cat[dim_cat["category_type"] == "Expense"].reset_index(drop=True)
    for offset, (_, crow) in enumerate(exp_cats.iterrows()):
        r_i = 19 + offset
        ws_dash.cell(row=r_i, column=1, value=crow["category_name"]).border = GRID_BORDER
        ws_dash.cell(row=r_i, column=2, value=crow["spend_nature"]).border = GRID_BORDER
        c_cnt = ws_dash.cell(row=r_i, column=3, value=f'=COUNTIFS({tx_range_cat},A{r_i},{tx_range_type},"Expense")')
        c_sum = ws_dash.cell(row=r_i, column=4, value=f'=SUMIFS({tx_range_amt},{tx_range_cat},A{r_i},{tx_range_type},"Expense")')
        c_shr = ws_dash.cell(row=r_i, column=5, value=f"=D{r_i}/$D$27")
        c_cnt.border = GRID_BORDER
        c_cnt.alignment = Alignment(horizontal="center")
        c_sum.border = GRID_BORDER
        c_sum.number_format = "₹#,##0.00"
        c_shr.border = GRID_BORDER
        c_shr.number_format = "0.00%"

    ws_dash.cell(row=27, column=1, value="TOTAL EXPENSES").font = BOLD_FONT
    ws_dash.cell(row=27, column=2, value="-").border = GRID_BORDER
    c_cnt_tot = ws_dash.cell(row=27, column=3, value="=SUM(C19:C26)")
    c_cnt_tot.font = BOLD_FONT
    c_cnt_tot.border = GRID_BORDER
    c_exp_tot = ws_dash.cell(row=27, column=4, value="=SUM(D19:D26)")
    c_exp_tot.font = BOLD_FONT
    c_exp_tot.number_format = "₹#,##0.00"
    c_exp_tot.border = GRID_BORDER
    c_shr_tot = ws_dash.cell(row=27, column=5, value="=SUM(E19:E26)")
    c_shr_tot.font = BOLD_FONT
    c_shr_tot.number_format = "0.00%"
    c_shr_tot.border = GRID_BORDER

    # Table 3: Payment Channel Mix (Rows 18-23, Cols G-I)
    ws_dash["G17"] = "3. Payment Channel Mix"
    ws_dash["G17"].font = BOLD_FONT
    for idx, h in enumerate(["Payment Channel", "Expense (INR)", "Share %"], start=7):
        ws_dash.cell(row=18, column=idx, value=h)
    for c in range(7, 10):
        cell = ws_dash.cell(row=18, column=c)
        cell.fill = NAVY_FILL
        cell.font = HDR_FONT
        cell.alignment = Alignment(horizontal="center")
        cell.border = GRID_BORDER

    for offset, (_, arow) in enumerate(dim_acc.iterrows()):
        r_i = 19 + offset
        ws_dash.cell(row=r_i, column=7, value=arow["payment_channel"]).border = GRID_BORDER
        c_amt = ws_dash.cell(row=r_i, column=8, value=f'=SUMIFS({tx_range_amt},{tx_range_ch},G{r_i},{tx_range_type},"Expense")')
        c_amt.number_format = "₹#,##0.00"
        c_amt.border = GRID_BORDER
        c_pct = ws_dash.cell(row=r_i, column=9, value=f"=H{r_i}/$D$27")
        c_pct.number_format = "0.00%"
        c_pct.border = GRID_BORDER

    # Embedded Native Excel Charts
    bar_chart = BarChart()
    bar_chart.type = "col"
    bar_chart.style = 10
    bar_chart.title = "Monthly Income vs. Expenses (INR)"
    bar_chart.y_axis.title = "INR"
    data_ref = Reference(ws_dash, min_col=3, min_row=8, max_col=4, max_row=14)
    cats_ref = Reference(ws_dash, min_col=2, min_row=9, max_row=14)
    bar_chart.add_data(data_ref, titles_from_data=True)
    bar_chart.set_categories(cats_ref)
    bar_chart.width = 16
    bar_chart.height = 9
    ws_dash.add_chart(bar_chart, "K4")

    pie_chart = PieChart()
    pie_chart.title = "Expense Distribution by Category"
    pie_data = Reference(ws_dash, min_col=4, min_row=18, max_row=26)
    pie_cats = Reference(ws_dash, min_col=1, min_row=19, max_row=26)
    pie_chart.add_data(pie_data, titles_from_data=True)
    pie_chart.set_categories(pie_cats)
    pie_chart.width = 16
    pie_chart.height = 9
    ws_dash.add_chart(pie_chart, "K22")

    auto_fit_columns(ws_dash, max_width=24)
    out_xlsx = EXCEL_DIR / "Personal_Expense_Tracker_Dashboard.xlsx"
    wb.save(out_xlsx)
    return out_xlsx


if __name__ == "__main__":
    dd = build_data_dictionary()
    ex = build_excel_dashboard()
    print(f"Generated {dd} and {ex}.")
