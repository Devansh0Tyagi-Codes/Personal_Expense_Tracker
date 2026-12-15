# P12 & P13: Power BI Star-Schema Model, DAX & 3-Page Report Guide

This directory contains all Power BI-ready Star-Schema tables (`fact_transactions.csv`, `dim_date.csv`, `dim_category.csv`, `dim_account.csv`, `dim_budget.csv`), pre-aggregated summary tables, custom color theme (`theme.json`), and DAX measures (`dax_measures.dax`).

> **Environment Transparency Note:** Microsoft Power BI Desktop is not installed on the local build environment, so a proprietary binary `.pbix` archive was not fabricated without Power BI Desktop. Follow the exact click-by-click steps below in Power BI Desktop (takes < 5 minutes) to materialize the interactive `.pbix` directly from the verified CSVs here.

---

## Part 1 (`P12`): Click-by-Click Data Model, Date Table & DAX Measures

### 1. Load Cleaned CSVs into Power BI Desktop
1. Open **Microsoft Power BI Desktop** → **Home → Get Data → Text/CSV**.
2. Load all five Star-Schema files from `powerbi/` (or `data/clean/`):
   - `fact_transactions.csv` (`67` rows — Fact hub)
   - `dim_date.csv` (`184` rows — Calendar Date dimension)
   - `dim_category.csv` (`12` rows — Category & Spend Nature lookup)
   - `dim_account.csv` (`4` rows — Payment Channel lookup)
   - `dim_budget.csv` (`6` rows — Monthly Budget Limits)
3. Open **Transform Data** (Power Query Editor) to verify data types: `amount` & `budget_limit` = **Fixed Decimal Number**, `date` = **Date**, `date_key` = **Whole Number**, keys (`year_month`, `budget_month`, `category_id`, `account_id`) = **Text** → click **Close & Apply**.

### 2. Mark the Date Table (`dim_date`)
1. Go to **Table View** and select `dim_date`.
2. Select **Table tools → Mark as date table → Mark as date table**.
3. Pick `date` (`Date` data type, continuous daily range `2026-07-01` to `2026-12-31`) → **OK**.
4. Select `dim_date[month_name]` → **Column tools → Sort by column → `year_month`**.

### 3. Configure Star-Schema Relationships (Model View)
Confirm active **One-to-Many (`1 : *`)**, **Single** cross-filter direction relationships:
- `dim_date[date_key]` (`1`) ──▶ `fact_transactions[date_key]` (`*`)
- `dim_category[category_id]` (`1`) ──▶ `fact_transactions[category_id]` (`*`)
- `dim_account[account_id]` (`1`) ──▶ `fact_transactions[account_id]` (`*`)
- `dim_budget[budget_month]` (`1`) ──▶ `fact_transactions[year_month]` (`*`)

### 4. Apply DAX Measures (`dax_measures.dax`)
- **`Total Income`:** Sums all transaction amounts where `type = "Income"` (`₹3,44,400.00`).
- **`Total Expenses`:** Sums all transaction amounts where `type = "Expense"` (`₹2,28,350.00`).
- **`Total Savings`:** Subtracts `[Total Expenses]` from `[Total Income]` (`₹1,16,050.00`).
- **`Savings Rate %`:** Safely divides `[Total Savings]` by `[Total Income]` (`33.70%`).
- **`Period Budget Limit`:** Sums active monthly target limits from `dim_budget[budget_limit]` (`₹2,28,000.00` total / `₹38,000.00` monthly).
- **`Budget Variance`:** Computes `[Period Budget Limit] - [Total Expenses]` (`-₹350.00` cumulative).
- **`Budget Utilization %`:** Divides `[Total Expenses]` by `[Period Budget Limit]` (`100.15%`).
- **`Budget Status`:** Categorizes utilization as `"EXCEEDED"` (`> 100%`), `"NEAR LIMIT"` (`>= 80%`), or `"WITHIN BUDGET"`.

---

## Part 2 (`P13`): 3-Page Report Layout, Slicers, Drill-Through & Formatting

| Report Page | Visuals Included | Slicers & Controls |
| :--- | :--- | :--- |
| **Page 1: Financial Overview** | 4 KPI Cards (`Total Income`, `Total Expenses`, `Total Savings`, `Savings Rate %`), **Clustered Column + Line Combo Chart** (Monthly Income, Expenses & `₹38,000` Budget Reference Line), **Donut / Pie Chart** (Expense Share by Category), **Summary Matrix** by Month | Dropdown Slicers: `dim_date[month_name]`, `dim_category[category_name]` |
| **Page 2: Categories & Channels** | **Horizontal Bar Chart** (`dim_category[category_name]` sorted by `[Total Expenses]`), **Stacked Bar Chart** (`dim_category[spend_nature]`: Fixed vs. Essential Variable vs. Discretionary), **Treemap / Column Chart** (`dim_account[payment_channel]` — Bank Transfer, Credit Card, UPI Wallet, Debit Card) | Slicers: `dim_account[payment_channel]`, `dim_category[spend_nature]`, `dim_date[is_weekend]` |
| **Page 3: Budget Breaches & Refunds** | **Conditional Bar Chart** (`[Budget Variance]` highlighting `Aug -₹4,700`, `Oct -₹3,700`, `Dec -₹5,700` in crimson red vs. `Sep +₹8,200` green), **Month-End Boundary Table** (`dim_date[is_month_end] = 1`), **Cashback & Refund Card** (`Other Income = ₹5,000.00`) | Slicers: `dim_budget[budget_month]`, `[Budget Status]` visual filter |

### Drill-Through Page (`Category Details`)
1. Add a dedicated hidden page named **`Category Details`**.
2. Drag `dim_category[category_name]` into the **Drill through → Keep all filters** pane.
3. Add a **Back button** (`Insert → Buttons → Back`) and a detailed Transaction Table (`date`, `transaction_id`, `payment_channel`, `description`, `amount`) so right-clicking any category slice drills directly to individual receipts.

### Formatting Tips (`theme.json`)
- Import `powerbi/theme.json` (**View → Themes → Browse for themes**) for crisp white visual cards (`#FFFFFF`) over a soft slate canvas (`#F8FAFC`) with high-contrast navy typography (`#0F172A`).
- Reserve **Crimson Red (`#DC2626`)** exclusively for budget breaches (`Aug`, `Oct`, `Dec`), **Amber (`#D97706`)** for `NEAR LIMIT` (`Jul`, `Nov`), and **Emerald (`#15803D`)** for income and compliant months (`Sep`).
- Format all INR measures with `₹#,##0.00` and enable **Data labels** on bar charts and donut slices (`>= 6%`).
