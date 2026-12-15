-- ============================================================================
-- File: sql/queries.sql (P8: 7 Analytical Business Queries for SQLite)
-- Project: Personal Expense Tracker and Budget Dashboard (Project No. 9)
-- Features Used: JOIN, GROUP BY, CASE expressions, LAG() & SUM() OVER ()
--
-- ORACLE DIFFERENCES SUMMARY:
--   - Replace COALESCE(x, 0) with NVL(x, 0).
--   - In Q7, Oracle uses SUM(CASE WHEN d.is_month_end = 1 ...) with identical ANSI windowing.
-- ============================================================================

-- Q1: Overall 6-Month Cashflow KPIs (Total Income, Expenses, Net Savings, Savings Rate %, Budget Cap)
-- ORACLE DIFFERENCE: Replace COALESCE with NVL.
SELECT
    COUNT(*) AS total_transactions,
    SUM(CASE WHEN f.type = 'Income'  THEN 1 ELSE 0 END) AS income_entries,
    SUM(CASE WHEN f.type = 'Expense' THEN 1 ELSE 0 END) AS expense_entries,
    ROUND(COALESCE(SUM(CASE WHEN f.type = 'Income'  THEN f.amount ELSE 0 END), 0), 2) AS total_income,
    ROUND(COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0), 2) AS total_expenses,
    ROUND(COALESCE(SUM(CASE WHEN f.type = 'Income'  THEN f.amount ELSE -f.amount END), 0), 2) AS net_savings,
    ROUND(
        (COALESCE(SUM(CASE WHEN f.type = 'Income' THEN f.amount ELSE -f.amount END), 0)
        / NULLIF(COALESCE(SUM(CASE WHEN f.type = 'Income' THEN f.amount ELSE 0 END), 0), 0)) * 100.0,
        2
    ) AS savings_rate_pct,
    ROUND((SELECT SUM(budget_limit) FROM dim_budget), 2) AS total_6m_budget
FROM fact_transactions f;

-- Q2: Monthly Budget Compliance & Breach Audit (JOIN + GROUP BY + CASE)
-- ORACLE DIFFERENCE: Replace COALESCE with NVL; view v_monthly_budget_summary mirrors this logic.
SELECT
    b.budget_month,
    b.month_name,
    ROUND(COALESCE(SUM(CASE WHEN f.type = 'Income'  THEN f.amount ELSE 0 END), 0), 2) AS monthly_income,
    ROUND(COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0), 2) AS monthly_expenses,
    ROUND(COALESCE(SUM(CASE WHEN f.type = 'Income'  THEN f.amount ELSE -f.amount END), 0), 2) AS monthly_savings,
    b.budget_limit,
    ROUND(b.budget_limit - COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0), 2) AS budget_variance,
    ROUND((COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0) / b.budget_limit) * 100.0, 2) AS utilization_pct,
    CASE
        WHEN COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0) > b.budget_limit
            THEN 'EXCEEDED'
        WHEN (COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0) / b.budget_limit) >= 0.80
            THEN 'NEAR LIMIT'
        ELSE 'WITHIN BUDGET'
    END AS budget_status
FROM dim_budget b
LEFT JOIN fact_transactions f
    ON b.budget_month = f.year_month
GROUP BY b.budget_id, b.budget_month, b.month_name, b.budget_limit
ORDER BY b.budget_month;

-- Q3: Month-over-Month Expense Change using LAG() Window Function
-- ORACLE DIFFERENCE: Window LAG() syntax is identical in Oracle 12c+/19c+; replace COALESCE with NVL if needed.
WITH monthly_exp AS (
    SELECT
        b.budget_month,
        b.month_name,
        ROUND(COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0), 2) AS monthly_expenses
    FROM dim_budget b
    LEFT JOIN fact_transactions f
        ON b.budget_month = f.year_month
    GROUP BY b.budget_month, b.month_name
)
SELECT
    budget_month,
    month_name,
    monthly_expenses,
    LAG(monthly_expenses) OVER (ORDER BY budget_month) AS prev_month_expenses,
    ROUND(monthly_expenses - LAG(monthly_expenses) OVER (ORDER BY budget_month), 2) AS mom_change_inr,
    ROUND(
        ((monthly_expenses - LAG(monthly_expenses) OVER (ORDER BY budget_month))
        / NULLIF(LAG(monthly_expenses) OVER (ORDER BY budget_month), 0)) * 100.0,
        2
    ) AS mom_change_pct
FROM monthly_exp
ORDER BY budget_month;

-- Q4: Expense Breakdown by Category with Share % (JOIN + GROUP BY + SUM() OVER ())
-- ORACLE DIFFERENCE: Identical ANSI SUM(SUM(...)) OVER () syntax in Oracle.
SELECT
    c.category_id,
    c.category_name,
    c.spend_nature,
    COUNT(f.transaction_id) AS tx_count,
    ROUND(SUM(f.amount), 2) AS total_spend,
    ROUND(AVG(f.amount), 2) AS avg_tx_spend,
    ROUND((SUM(f.amount) * 100.0) / SUM(SUM(f.amount)) OVER (), 2) AS share_pct
FROM fact_transactions f
JOIN dim_category c
    ON f.category_id = c.category_id
WHERE f.type = 'Expense'
GROUP BY c.category_id, c.category_name, c.spend_nature
ORDER BY total_spend DESC;

-- Q5: Payment Channel / Account Mix (Expenses & Inflows by Account Dimension)
-- ORACLE DIFFERENCE: Identical ANSI JOIN + conditional aggregation in Oracle.
SELECT
    a.account_id,
    a.payment_channel,
    a.account_name,
    COUNT(f.transaction_id) AS total_tx,
    ROUND(SUM(CASE WHEN f.type = 'Income'  THEN f.amount ELSE 0 END), 2) AS total_inflow,
    ROUND(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 2) AS total_expense,
    ROUND(
        (SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END) * 100.0)
        / NULLIF(SUM(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END)) OVER (), 0),
        2
    ) AS expense_share_pct
FROM dim_account a
LEFT JOIN fact_transactions f
    ON a.account_id = f.account_id
GROUP BY a.account_id, a.payment_channel, a.account_name
ORDER BY total_expense DESC;

-- Q6: Fixed vs. Essential Variable vs. Discretionary Expense Split
-- ORACLE DIFFERENCE: Uses spend_nature from dim_category; identical in Oracle.
SELECT
    c.spend_nature,
    COUNT(f.transaction_id) AS tx_count,
    ROUND(SUM(f.amount), 2) AS total_spend,
    ROUND((SUM(f.amount) * 100.0) / SUM(SUM(f.amount)) OVER (), 2) AS share_pct
FROM fact_transactions f
JOIN dim_category c
    ON f.category_id = c.category_id
WHERE f.type = 'Expense'
GROUP BY c.spend_nature
ORDER BY total_spend DESC;

-- Q7: Calendar Timing (Weekend vs Weekday, Month-End Boundary) & Cashback/Refund Audit
-- ORACLE DIFFERENCE: Uses dim_date boundary flags; replace COALESCE with NVL in Oracle.
SELECT
    CASE
        WHEN d.is_month_end = 1 AND f.type = 'Expense' THEN 'Month-End Boundary Expense'
        WHEN f.category = 'Other Income' THEN 'Cashback / Refund Credit'
        WHEN d.is_weekend = 1 AND f.type = 'Expense' THEN 'Weekend Expense'
        WHEN d.is_weekend = 0 AND f.type = 'Expense' THEN 'Weekday Expense'
        ELSE 'Primary / Secondary Income'
    END AS segment_label,
    COUNT(f.transaction_id) AS tx_count,
    ROUND(SUM(f.amount), 2) AS total_amount
FROM fact_transactions f
JOIN dim_date d
    ON f.date_key = d.date_key
GROUP BY segment_label
ORDER BY total_amount DESC;
