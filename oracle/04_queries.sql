-- ============================================================================
-- File: oracle/04_queries.sql (7 Analytical Business Queries for Oracle SQL)
-- Project: Personal Expense Tracker and Budget Dashboard (Project No. 9)
-- ============================================================================

SET DEFINE OFF;

-- Q1: Overall 6-Month Cashflow KPIs
SELECT
    COUNT(*) AS TOTAL_TRANSACTIONS,
    ROUND(NVL(SUM(CASE WHEN TX_TYPE = 'Income'  THEN AMOUNT ELSE 0 END), 0), 2) AS TOTAL_INCOME,
    ROUND(NVL(SUM(CASE WHEN TX_TYPE = 'Expense' THEN AMOUNT ELSE 0 END), 0), 2) AS TOTAL_EXPENSES,
    ROUND(NVL(SUM(CASE WHEN TX_TYPE = 'Income'  THEN AMOUNT ELSE -AMOUNT END), 0), 2) AS NET_SAVINGS,
    ROUND(
        (NVL(SUM(CASE WHEN TX_TYPE = 'Income' THEN AMOUNT ELSE -AMOUNT END), 0)
        / NULLIF(NVL(SUM(CASE WHEN TX_TYPE = 'Income' THEN AMOUNT ELSE 0 END), 0), 0)) * 100,
        2
    ) AS SAVINGS_RATE_PCT
FROM FACT_TRANSACTIONS;

-- Q2: Monthly Budget Status from View
SELECT * FROM V_MONTHLY_BUDGET_SUMMARY;

-- Q3: Month-over-Month Expense Change using LAG()
WITH MONTHLY_EXP AS (
    SELECT
        b.BUDGET_MONTH,
        b.MONTH_NAME,
        ROUND(NVL(SUM(CASE WHEN f.TX_TYPE = 'Expense' THEN f.AMOUNT ELSE 0 END), 0), 2) AS MONTHLY_EXPENSES
    FROM DIM_BUDGET b
    LEFT JOIN FACT_TRANSACTIONS f
        ON b.BUDGET_MONTH = f.YEAR_MONTH
    GROUP BY b.BUDGET_MONTH, b.MONTH_NAME
)
SELECT
    BUDGET_MONTH,
    MONTH_NAME,
    MONTHLY_EXPENSES,
    LAG(MONTHLY_EXPENSES) OVER (ORDER BY BUDGET_MONTH) AS PREV_MONTH_EXPENSES,
    ROUND(MONTHLY_EXPENSES - LAG(MONTHLY_EXPENSES) OVER (ORDER BY BUDGET_MONTH), 2) AS MOM_CHANGE_INR
FROM MONTHLY_EXP
ORDER BY BUDGET_MONTH;

-- Q4: Category Spend Breakdown from View
SELECT * FROM V_CATEGORY_EXPENSE_SHARE;

-- Q5: Payment Channel Mix
SELECT
    a.ACCOUNT_ID,
    a.PAYMENT_CHANNEL,
    a.ACCOUNT_NAME,
    COUNT(f.TRANSACTION_ID) AS TOTAL_TX,
    ROUND(NVL(SUM(CASE WHEN f.TX_TYPE = 'Income'  THEN f.AMOUNT ELSE 0 END), 0), 2) AS TOTAL_INFLOW,
    ROUND(NVL(SUM(CASE WHEN f.TX_TYPE = 'Expense' THEN f.AMOUNT ELSE 0 END), 0), 2) AS TOTAL_EXPENSE
FROM DIM_ACCOUNT a
LEFT JOIN FACT_TRANSACTIONS f
    ON a.ACCOUNT_ID = f.ACCOUNT_ID
GROUP BY a.ACCOUNT_ID, a.PAYMENT_CHANNEL, a.ACCOUNT_NAME
ORDER BY TOTAL_EXPENSE DESC;

-- Q6: Spend Nature Tier Split (Fixed vs. Essential Variable vs. Discretionary)
SELECT
    c.SPEND_NATURE,
    COUNT(f.TRANSACTION_ID) AS TX_COUNT,
    ROUND(SUM(f.AMOUNT), 2) AS TOTAL_SPEND,
    ROUND((SUM(f.AMOUNT) * 100) / SUM(SUM(f.AMOUNT)) OVER (), 2) AS SHARE_PCT
FROM FACT_TRANSACTIONS f
JOIN DIM_CATEGORY c
    ON f.CATEGORY_ID = c.CATEGORY_ID
WHERE f.TX_TYPE = 'Expense'
GROUP BY c.SPEND_NATURE
ORDER BY TOTAL_SPEND DESC;

-- Q7: Calendar Boundary & Refund Audit
SELECT
    CASE
        WHEN d.IS_MONTH_END = 1 AND f.TX_TYPE = 'Expense' THEN 'Month-End Boundary Expense'
        WHEN f.CATEGORY = 'Other Income' THEN 'Cashback / Refund Credit'
        WHEN d.IS_WEEKEND = 1 AND f.TX_TYPE = 'Expense' THEN 'Weekend Expense'
        WHEN d.IS_WEEKEND = 0 AND f.TX_TYPE = 'Expense' THEN 'Weekday Expense'
        ELSE 'Primary / Secondary Income'
    END AS SEGMENT_LABEL,
    COUNT(f.TRANSACTION_ID) AS TX_COUNT,
    ROUND(SUM(f.AMOUNT), 2) AS TOTAL_AMOUNT
FROM FACT_TRANSACTIONS f
JOIN DIM_DATE d
    ON f.DATE_KEY = d.DATE_KEY
GROUP BY
    CASE
        WHEN d.IS_MONTH_END = 1 AND f.TX_TYPE = 'Expense' THEN 'Month-End Boundary Expense'
        WHEN f.CATEGORY = 'Other Income' THEN 'Cashback / Refund Credit'
        WHEN d.IS_WEEKEND = 1 AND f.TX_TYPE = 'Expense' THEN 'Weekend Expense'
        WHEN d.IS_WEEKEND = 0 AND f.TX_TYPE = 'Expense' THEN 'Weekday Expense'
        ELSE 'Primary / Secondary Income'
    END
ORDER BY TOTAL_AMOUNT DESC;
