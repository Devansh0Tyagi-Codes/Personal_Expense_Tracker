"""P8: Create SQLite Star-Schema database, load cleaned CSVs, run 7 SQL queries,
export each result to CSV, and generate synchronized Oracle INSERT scripts.
"""

from __future__ import annotations

import re
import sqlite3
from pathlib import Path
from typing import Dict, List

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
DB_PATH = PROJECT_ROOT / "data" / "expense_tracker.db"
SCHEMA_SQL = PROJECT_ROOT / "sql" / "schema.sql"
QUERIES_SQL = PROJECT_ROOT / "sql" / "queries.sql"
QUERY_OUT_DIR = PROJECT_ROOT / "reports" / "query_results"
ORACLE_LOAD_SQL = PROJECT_ROOT / "oracle" / "02_load_data.sql"

QUERY_FILENAMES: Dict[str, str] = {
    "Q1": "q1_overall_kpis.csv",
    "Q2": "q2_monthly_budget_audit.csv",
    "Q3": "q3_mom_expense_trend.csv",
    "Q4": "q4_category_breakdown.csv",
    "Q5": "q5_payment_channel_mix.csv",
    "Q6": "q6_spend_nature_split.csv",
    "Q7": "q7_calendar_timing_and_refunds.csv",
}


def parse_named_queries(sql_text: str) -> List[tuple[str, str]]:
    """Extract named (-- Q1: ... through -- Q7: ...) SQL statements from queries.sql."""
    blocks = re.split(r"(?m)^--\s*(Q\d+):.*$", sql_text)
    parsed: List[tuple[str, str]] = []
    # blocks[0] is header; then pairs of (Q#, sql_body)
    for idx in range(1, len(blocks), 2):
        q_label = blocks[idx].strip()
        q_body = blocks[idx + 1].strip()
        # Strip inline comment lines and keep statement up to semicolon
        lines = [line for line in q_body.splitlines() if not line.strip().startswith("--")]
        stmt = "\n".join(lines).strip().rstrip(";").strip()
        if stmt:
            parsed.append((q_label, stmt))
    return parsed


def _sql_quote(val: object) -> str:
    return "'" + str(val).replace("'", "''") + "'"


def export_oracle_load_script(
    dim_date: pd.DataFrame,
    dim_category: pd.DataFrame,
    dim_account: pd.DataFrame,
    dim_budget: pd.DataFrame,
    fact_tx: pd.DataFrame,
    out_path: Path = ORACLE_LOAD_SQL,
) -> None:
    """Generate oracle/02_load_data.sql directly from cleaned CSV tables."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    lines: List[str] = [
        "-- ============================================================================",
        "-- File: oracle/02_load_data.sql (Auto-generated from data/clean/*.csv)",
        "-- Project: Personal Expense Tracker and Budget Dashboard (Project No. 9)",
        "-- ============================================================================",
        "",
        "SET DEFINE OFF;",
        "",
        "-- 1. DIM_CATEGORY",
    ]
    for _, r in dim_category.iterrows():
        lines.append(
            f"INSERT INTO DIM_CATEGORY (CATEGORY_ID, CATEGORY_NAME, CATEGORY_TYPE, SPEND_NATURE) VALUES "
            f"({_sql_quote(r['category_id'])}, {_sql_quote(r['category_name'])}, "
            f"{_sql_quote(r['category_type'])}, {_sql_quote(r['spend_nature'])});"
        )

    lines.append("\n-- 2. DIM_ACCOUNT")
    for _, r in dim_account.iterrows():
        lines.append(
            f"INSERT INTO DIM_ACCOUNT (ACCOUNT_ID, ACCOUNT_NAME, PAYMENT_CHANNEL, STATUS) VALUES "
            f"({_sql_quote(r['account_id'])}, {_sql_quote(r['account_name'])}, "
            f"{_sql_quote(r['payment_channel'])}, {_sql_quote(r['status'])});"
        )

    lines.append("\n-- 3. DIM_BUDGET")
    for _, r in dim_budget.iterrows():
        lines.append(
            f"INSERT INTO DIM_BUDGET (BUDGET_ID, BUDGET_MONTH, MONTH_NAME, BUDGET_LIMIT) VALUES "
            f"({int(r['budget_id'])}, {_sql_quote(r['budget_month'])}, "
            f"{_sql_quote(r['month_name'])}, {float(r['budget_limit']):.2f});"
        )

    lines.append("\n-- 4. DIM_DATE")
    for _, r in dim_date.iterrows():
        lines.append(
            f"INSERT INTO DIM_DATE (DATE_KEY, CAL_DATE, YEAR_NUM, QUARTER_LABEL, MONTH_NUM, "
            f"YEAR_MONTH, MONTH_NAME, DAY_OF_WEEK, IS_WEEKEND, IS_MONTH_END) VALUES "
            f"({int(r['date_key'])}, TO_DATE({_sql_quote(r['date'])}, 'YYYY-MM-DD'), "
            f"{int(r['year'])}, {_sql_quote(r['quarter'])}, {int(r['month_num'])}, "
            f"{_sql_quote(r['year_month'])}, {_sql_quote(r['month_name'])}, "
            f"{_sql_quote(r['day_of_week'])}, {int(r['is_weekend'])}, {int(r['is_month_end'])});"
        )

    lines.append("\n-- 5. FACT_TRANSACTIONS")
    for _, r in fact_tx.iterrows():
        lines.append(
            f"INSERT INTO FACT_TRANSACTIONS (TRANSACTION_ID, DATE_KEY, TX_DATE, YEAR_MONTH, MONTH_NAME, "
            f"TX_TYPE, CATEGORY_ID, CATEGORY, ACCOUNT_ID, PAYMENT_CHANNEL, DESCRIPTION, AMOUNT, IS_RECURRING) VALUES "
            f"({_sql_quote(r['transaction_id'])}, {int(r['date_key'])}, "
            f"TO_DATE({_sql_quote(r['date'])}, 'YYYY-MM-DD'), {_sql_quote(r['year_month'])}, "
            f"{_sql_quote(r['month_name'])}, {_sql_quote(r['type'])}, {_sql_quote(r['category_id'])}, "
            f"{_sql_quote(r['category'])}, {_sql_quote(r['account_id'])}, {_sql_quote(r['payment_channel'])}, "
            f"{_sql_quote(r['description'])}, {float(r['amount']):.2f}, {_sql_quote(r['is_recurring'])});"
        )

    lines.append("\nCOMMIT;")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def load_and_execute_sql(
    clean_dir: Path = CLEAN_DIR,
    db_path: Path = DB_PATH,
    schema_path: Path = SCHEMA_SQL,
    queries_path: Path = QUERIES_SQL,
    out_dir: Path = QUERY_OUT_DIR,
) -> Dict[str, object]:
    """Build SQLite Star Schema, load cleaned CSVs, run 7 SQL queries, and export CSVs."""
    out_dir.mkdir(parents=True, exist_ok=True)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    dim_date = pd.read_csv(clean_dir / "dim_date.csv")
    dim_category = pd.read_csv(clean_dir / "dim_category.csv")
    dim_account = pd.read_csv(clean_dir / "dim_account.csv")
    dim_budget = pd.read_csv(clean_dir / "dim_budget.csv")
    fact_tx = pd.read_csv(clean_dir / "fact_transactions.csv")

    with sqlite3.connect(db_path) as conn:
        conn.executescript(schema_path.read_text(encoding="utf-8"))
        conn.execute("PRAGMA foreign_keys = ON;")

        dim_date.to_sql("dim_date", conn, if_exists="append", index=False)
        dim_category.to_sql("dim_category", conn, if_exists="append", index=False)
        dim_account.to_sql("dim_account", conn, if_exists="append", index=False)
        dim_budget.to_sql("dim_budget", conn, if_exists="append", index=False)
        fact_tx.to_sql("fact_transactions", conn, if_exists="append", index=False)
        conn.commit()

        queries = parse_named_queries(queries_path.read_text(encoding="utf-8"))
        saved_files: List[str] = []
        for q_label, stmt in queries:
            res_df = pd.read_sql_query(stmt, conn)
            filename = QUERY_FILENAMES.get(q_label, f"{q_label.lower()}_result.csv")
            target = out_dir / filename
            res_df.to_csv(target, index=False)
            saved_files.append(str(target))

    export_oracle_load_script(dim_date, dim_category, dim_account, dim_budget, fact_tx)

    return {
        "db_path": str(db_path),
        "queries_executed": len(saved_files),
        "saved_files": saved_files,
        "oracle_load_sql": str(ORACLE_LOAD_SQL),
    }


if __name__ == "__main__":
    # Re-run cleaning first only if needed; here run directly on data/clean
    summary = load_and_execute_sql()
    print(
        f"SQLite DB created at {summary['db_path']}; executed {summary['queries_executed']} SQL queries "
        f"and generated {summary['oracle_load_sql']}."
    )
