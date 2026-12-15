# P7: Star-Schema Architecture, Oracle Differences & Draw.io Diagram Guide

![Star-Schema and Oracle PL/SQL Architecture](./er_star_schema.png)

---

## 1. Star-Schema Design Overview (`sql/schema.sql`)
- **Central Fact Table:** `fact_transactions` (`67` rows, grain = 1 validated financial transaction).
- **4 Dimension Tables (`1 : *` single-direction relationships):**
  1. `dim_date` (`184` rows): Calendar dates `2026-07-01..2026-12-31`, `year_month`, `quarter`, `is_weekend`, and `is_month_end` boundary flag.
  2. `dim_category` (`12` rows): `category_id`, `category_name`, `category_type` (`Income`/`Expense`), and `spend_nature` (`Fixed`, `Essential Variable`, `Discretionary`, `Growth & Learning`, inflows).
  3. `dim_account` (`4` rows): `account_id`, `account_name`, `payment_channel` (`Bank Transfer`, `Credit Card`, `UPI Wallet`, `Debit Card`), and `status`.
  4. `dim_budget` (`6` rows): `budget_id`, `budget_month`, `month_name`, and `budget_limit = ₹38,000.00`.

---

## 2. Key SQLite vs. Oracle Database Differences (`oracle/`)

| Feature | SQLite (`sql/schema.sql`, `sql/queries.sql`) | Oracle 19c/21c (`oracle/*.sql`) |
| :--- | :--- | :--- |
| **Numeric Types** | `INTEGER`, `REAL` | `NUMBER(8)`, `NUMBER(10)`, `NUMBER(12, 2)` |
| **String & Date Types** | `TEXT` (`'YYYY-MM-DD'`) | `VARCHAR2(n)`, `CHAR(7)`, `DATE` with `TO_DATE('YYYY-MM-DD', 'YYYY-MM-DD')` |
| **View Creation** | `DROP VIEW IF EXISTS ...; CREATE VIEW ...` | `CREATE OR REPLACE VIEW ...` |
| **Null Handling** | `COALESCE(expr, 0)` | `NVL(expr, 0)` |
| **Ampersand (`&`) Safety** | Treated as normal literal text | Requires `SET DEFINE OFF;` so `'Housing & Rent'` and `'Food & Dining'` do not prompt for substitution variables |
| **Stored Budget Check** | Computed via `CASE` in `v_monthly_budget_summary` | Compiled PL/SQL procedure `check_monthly_budget(p_month)` with `DBMS_OUTPUT` alerts |

---

## 3. Draw.io Layout Guide (If Recreating Manually)
1. Open [app.diagrams.net](https://app.diagrams.net) and create a blank canvas (`Landscape`, `16:9`).
2. Place an **Entity Relation → Table** shape in the center colored Emerald (`#15803D`) for `fact_transactions` listing `PK transaction_id` and four `FK` keys (`date_key`, `year_month`, `category_id`, `account_id`).
3. Place four Navy (`#0F172A`) dimension tables symmetrically at the corners: **Top-Left:** `dim_date`, **Bottom-Left:** `dim_budget`, **Top-Right:** `dim_category`, **Bottom-Right:** `dim_account`.
4. Connect each dimension PK (`1`) to `fact_transactions` FK (`*`) using Crow's Foot notation (`1:*` arrows).
5. Place a secondary panel on the right summarizing the Oracle `V_MONTHLY_BUDGET_SUMMARY` view and `check_monthly_budget` PL/SQL procedure.
