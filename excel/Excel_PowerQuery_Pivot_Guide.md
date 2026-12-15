# P14: Excel Power Query, PivotTables & Formula Cross-Check Guide

This guide documents the Excel workflow implemented alongside [`Personal_Expense_Tracker_Dashboard.xlsx`](./Personal_Expense_Tracker_Dashboard.xlsx).

---

## 1. Power Query Cleaning Steps (`Data → Get Data → From Text/CSV`)
1. Import `data/raw/raw_transactions.csv` into Power Query Editor.
2. **Fix Text & Whitespace:** Select `type` and `category` → **Transform → Format → Trim** and **Capitalize Each Word** (`"  food & dining "` → `"Food & Dining"`).
3. **Strip Currency Noise & Replace Errors:** Replace `"₹"`, `"INR"`, and `","` in `amount`; change type to **Decimal Number**; use **Replace Errors** with `null` and filter `amount <= 0` or `date = null` into a separate **Quarantined Rows** audit query (zero silent drops).
4. **Impute Blank Categories:** Add a Conditional Column checking `description` keywords (`"Pharmacy"` → `"Healthcare"`, `"Broadband"` → `"Utilities & Bills"`, `"Refund"` → `"Other Income"`).
5. **Remove Duplicates:** Select `transaction_id` → **Home → Remove Rows → Remove Duplicates** (eliminates `TX-2005`, `TX-2037` duplicates).
6. **Close & Load** to the `Cleaned Transactions` worksheet (`67` verified rows).

---

## 2. PivotTables & Dashboard Slicers
Build four PivotTables from `Cleaned Transactions` onto a `Pivot Summary` sheet:
1. **Monthly Cashflow Pivot:** Rows = `year_month`, Columns = `type`, Values = `Sum of amount`.
2. **Category Spend Pivot:** Rows = `category`, Filter = `type = Expense`, Values = `Sum of amount` (sorted descending) + `% of Grand Total`.
3. **Payment Channel Pivot:** Rows = `payment_channel`, Columns = `type`, Values = `Sum of amount` & `Count of transaction_id`.
4. **Budget Status & Month-End Pivot:** Group by `year_month` and compare against `INR 38,000.00` monthly ceiling.

Insert connected **Slicers** (`PivotTable Analyze → Insert Slicer`) for `month_name`, `type`, `category`, and `payment_channel`, and link them to all PivotTables via **Report Connections**.

---

## 3. Cross-Check Formulas (Live in `Executive Dashboard` Sheet)
- **Total Income:** `=SUMIF('Cleaned Transactions'!$E$2:$E$68,"Income",'Cleaned Transactions'!$I$2:$I$68)` → `₹3,44,400.00`
- **Total Expenses:** `=SUMIF('Cleaned Transactions'!$E$2:$E$68,"Expense",'Cleaned Transactions'!$I$2:$I$68)` → `₹2,28,350.00`
- **Net Savings & Rate:** `=A5-C5` (`₹1,16,050.00`) and `=IF(A5>0,E5/A5,0)` (`33.70%`)
- **Monthly Expense Lookup:** `=SUMIFS('Cleaned Transactions'!$I$2:$I$68,'Cleaned Transactions'!$C$2:$C$68,A9,'Cleaned Transactions'!$E$2:$E$68,"Expense")`
- **Budget Breach Flag:** `=IF(D9>F9,"EXCEEDED",IF(H9>=0.8,"NEAR LIMIT","WITHIN BUDGET"))`
- **Category Count & Total:** `=COUNTIFS('Cleaned Transactions'!$F$2:$F$68,A19,'Cleaned Transactions'!$E$2:$E$68,"Expense")` and `SUMIFS(...)`
