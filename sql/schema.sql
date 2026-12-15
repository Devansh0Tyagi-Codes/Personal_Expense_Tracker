-- ============================================================================
-- File: sql/schema.sql (P7: 5-Table Star Schema DDL for SQLite 3)
-- Project: Personal Expense Tracker and Budget Dashboard (Project No. 9)
-- Author: Devansh Tyagi
--
-- ORACLE DIFFERENCES SUMMARY:
--   1. Data Types: SQLite INTEGER/REAL/TEXT map to Oracle NUMBER(10)/NUMBER(12,2)/VARCHAR2(n) or CHAR(7).
--   2. Dates: SQLite stores ISO-8601 TEXT ('YYYY-MM-DD'); Oracle uses DATE with TO_DATE('YYYY-MM-DD','YYYY-MM-DD').
--   3. Views: SQLite requires DROP VIEW IF EXISTS + CREATE VIEW; Oracle uses CREATE OR REPLACE VIEW.
--   4. Null Coalescing: SQLite uses COALESCE(expr, 0); Oracle uses NVL(expr, 0).
--   5. Substitution Variables: Oracle scripts require SET DEFINE OFF; so '&' in 'Housing & Rent' / 'Food & Dining'
--      does not trigger interactive prompts in SQL*Plus / SQL Developer.
-- ============================================================================

PRAGMA foreign_keys = OFF;

DROP VIEW IF EXISTS v_monthly_budget_summary;
DROP TABLE IF EXISTS fact_transactions;
DROP TABLE IF EXISTS dim_budget;
DROP TABLE IF EXISTS dim_account;
DROP TABLE IF EXISTS dim_category;
DROP TABLE IF EXISTS dim_date;

PRAGMA foreign_keys = ON;

-- 1. Calendar Dimension (P12 Date Table; includes is_month_end boundary flag)
-- ORACLE DIFFERENCE: NUMBER(8) PK, DATE column, NUMBER(1) CHECK (is_month_end IN (0, 1))
CREATE TABLE dim_date (
    date_key      INTEGER PRIMARY KEY,
    date          TEXT    NOT NULL UNIQUE,
    year          INTEGER NOT NULL,
    quarter       TEXT    NOT NULL,
    month_num     INTEGER NOT NULL CHECK (month_num BETWEEN 1 AND 12),
    year_month    TEXT    NOT NULL,
    month_name    TEXT    NOT NULL,
    day_of_week   TEXT    NOT NULL,
    is_weekend    INTEGER NOT NULL CHECK (is_weekend IN (0, 1)),
    is_month_end  INTEGER NOT NULL CHECK (is_month_end IN (0, 1))
);

-- 2. Category Dimension
-- ORACLE DIFFERENCE: VARCHAR2(10) PK, VARCHAR2(60) UNIQUE, requires SET DEFINE OFF for '&' literals
CREATE TABLE dim_category (
    category_id    TEXT PRIMARY KEY,
    category_name  TEXT NOT NULL UNIQUE,
    category_type  TEXT NOT NULL CHECK (category_type IN ('Income', 'Expense')),
    spend_nature   TEXT NOT NULL
);

-- 3. Payment Account / Channel Dimension
-- ORACLE DIFFERENCE: VARCHAR2(12) PK, VARCHAR2(60) account_name/payment_channel
CREATE TABLE dim_account (
    account_id       TEXT PRIMARY KEY,
    account_name     TEXT NOT NULL,
    payment_channel  TEXT NOT NULL UNIQUE,
    status           TEXT NOT NULL CHECK (status IN ('Active', 'Inactive'))
);

-- 4. Monthly Budget Target Dimension
-- ORACLE DIFFERENCE: budget_id -> NUMBER(10), budget_month -> CHAR(7), budget_limit -> NUMBER(12,2)
CREATE TABLE dim_budget (
    budget_id     INTEGER PRIMARY KEY,
    budget_month  TEXT    NOT NULL UNIQUE,
    month_name    TEXT    NOT NULL,
    budget_limit  REAL    NOT NULL CHECK (budget_limit > 0)
);

-- 5. Central Transaction Fact Table (Star Schema Hub)
-- ORACLE DIFFERENCE: transaction_id -> VARCHAR2(20), tx_date -> DATE, amount -> NUMBER(12,2)
CREATE TABLE fact_transactions (
    transaction_id   TEXT    PRIMARY KEY,
    date_key         INTEGER NOT NULL,
    date             TEXT    NOT NULL,
    year_month       TEXT    NOT NULL,
    month_name       TEXT    NOT NULL,
    type             TEXT    NOT NULL CHECK (type IN ('Income', 'Expense')),
    category_id      TEXT    NOT NULL,
    category         TEXT    NOT NULL,
    account_id       TEXT    NOT NULL,
    payment_channel  TEXT    NOT NULL,
    description      TEXT    NOT NULL,
    amount           REAL    NOT NULL CHECK (amount > 0),
    is_recurring     TEXT    NOT NULL CHECK (is_recurring IN ('Yes', 'No')),
    FOREIGN KEY (date_key)    REFERENCES dim_date (date_key),
    FOREIGN KEY (category_id) REFERENCES dim_category (category_id),
    FOREIGN KEY (account_id)  REFERENCES dim_account (account_id),
    FOREIGN KEY (year_month)  REFERENCES dim_budget (budget_month)
);

CREATE INDEX idx_fact_month_type ON fact_transactions (year_month, type);
CREATE INDEX idx_fact_category   ON fact_transactions (category_id);
CREATE INDEX idx_fact_account    ON fact_transactions (account_id);

-- 6. Reporting View: Monthly Income, Expense, Savings & Budget Breach Status
-- ORACLE DIFFERENCE: Uses CREATE OR REPLACE VIEW and NVL() instead of COALESCE().
CREATE VIEW v_monthly_budget_summary AS
SELECT
    b.budget_month,
    b.month_name,
    ROUND(COALESCE(SUM(CASE WHEN f.type = 'Income'  THEN f.amount ELSE 0 END), 0), 2) AS monthly_income,
    ROUND(COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0), 2) AS monthly_expenses,
    ROUND(COALESCE(SUM(CASE WHEN f.type = 'Income'  THEN f.amount ELSE -f.amount END), 0), 2) AS monthly_savings,
    b.budget_limit,
    ROUND(b.budget_limit - COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0), 2) AS budget_variance,
    ROUND((COALESCE(SUM(CASE WHEN f.type = 'Expense' THEN f.amount ELSE 0 END), 0) / b.budget_limit) * 100.0, 2) AS budget_utilization_pct,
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
