-- ============================================================================
-- File: oracle/05_plsql_budget_check.sql (PL/SQL Budget Breach Audit Procedure)
-- Project: Personal Expense Tracker and Budget Dashboard (Project No. 9)
-- Description: Evaluates monthly spending against DIM_BUDGET.BUDGET_LIMIT and
--              flags EXCEEDED, NEAR LIMIT, or WITHIN BUDGET via DBMS_OUTPUT.
-- ============================================================================

SET DEFINE OFF;
SET SERVEROUTPUT ON;

CREATE OR REPLACE PROCEDURE check_monthly_budget (
    p_month IN VARCHAR2
) IS
    v_month           CHAR(7);
    v_budget_limit    DIM_BUDGET.BUDGET_LIMIT%TYPE;
    v_total_expenses  NUMBER(12, 2) := 0;
    v_total_income    NUMBER(12, 2) := 0;
    v_difference      NUMBER(12, 2) := 0;
    v_utilization     NUMBER(6, 2)  := 0;
BEGIN
    v_month := TRIM(p_month);

    SELECT BUDGET_LIMIT
    INTO v_budget_limit
    FROM DIM_BUDGET
    WHERE BUDGET_MONTH = v_month;

    IF v_budget_limit IS NULL OR v_budget_limit <= 0 THEN
        DBMS_OUTPUT.PUT_LINE('ERROR: Invalid budget limit configured for ' || v_month);
        RETURN;
    END IF;

    SELECT
        NVL(SUM(CASE WHEN TX_TYPE = 'Expense' THEN AMOUNT ELSE 0 END), 0),
        NVL(SUM(CASE WHEN TX_TYPE = 'Income'  THEN AMOUNT ELSE 0 END), 0)
    INTO v_total_expenses, v_total_income
    FROM FACT_TRANSACTIONS
    WHERE YEAR_MONTH = v_month;

    v_utilization := ROUND((v_total_expenses / v_budget_limit) * 100, 2);

    DBMS_OUTPUT.PUT_LINE('============================================================');
    DBMS_OUTPUT.PUT_LINE('PL/SQL Monthly Budget Audit   : ' || v_month);
    DBMS_OUTPUT.PUT_LINE('Total Monthly Income          : INR ' || TO_CHAR(v_total_income, 'FM999,999,990.00'));
    DBMS_OUTPUT.PUT_LINE('Configured Budget Limit       : INR ' || TO_CHAR(v_budget_limit, 'FM999,999,990.00'));
    DBMS_OUTPUT.PUT_LINE('Actual Monthly Expenses       : INR ' || TO_CHAR(v_total_expenses, 'FM999,999,990.00'));
    DBMS_OUTPUT.PUT_LINE('Budget Utilization            : ' || TO_CHAR(v_utilization, 'FM990.00') || '%');

    IF v_total_expenses > v_budget_limit THEN
        v_difference := v_total_expenses - v_budget_limit;
        DBMS_OUTPUT.PUT_LINE(
            'ALERT [EXCEEDED]: Over budget by INR ' || TO_CHAR(v_difference, 'FM999,999,990.00') || '!'
        );
    ELSIF v_utilization >= 80 THEN
        v_difference := v_budget_limit - v_total_expenses;
        DBMS_OUTPUT.PUT_LINE(
            'CAUTION [NEAR LIMIT]: Remaining headroom INR ' || TO_CHAR(v_difference, 'FM999,999,990.00')
        );
    ELSE
        v_difference := v_budget_limit - v_total_expenses;
        DBMS_OUTPUT.PUT_LINE(
            'OK [WITHIN BUDGET]: Remaining headroom INR ' || TO_CHAR(v_difference, 'FM999,999,990.00')
        );
    END IF;
    DBMS_OUTPUT.PUT_LINE('============================================================');

EXCEPTION
    WHEN NO_DATA_FOUND THEN
        DBMS_OUTPUT.PUT_LINE('ERROR: No budget configuration found for month ' || p_month);
    WHEN OTHERS THEN
        DBMS_OUTPUT.PUT_LINE('ERROR: Unexpected failure during PL/SQL audit - ' || SQLERRM);
END check_monthly_budget;
/

-- Audit all 6 months (Jul 2026 - Dec 2026)
BEGIN
    FOR rec IN (SELECT BUDGET_MONTH FROM DIM_BUDGET ORDER BY BUDGET_MONTH) LOOP
        check_monthly_budget(rec.BUDGET_MONTH);
    END LOOP;
END;
/
