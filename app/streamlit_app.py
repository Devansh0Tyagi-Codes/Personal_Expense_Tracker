"""P11: Interactive Streamlit Dashboard for Personal Expense Tracker & Budget Dashboard.

Run locally with:
    streamlit run app/streamlit_app.py
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable, Tuple

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"


def load_dashboard_data(clean_dir: Path = CLEAN_DIR) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Load cleaned fact transactions joined with category spend_nature and budget targets."""
    fact = pd.read_csv(clean_dir / "fact_transactions.csv")
    dim_budget = pd.read_csv(clean_dir / "dim_budget.csv")
    dim_cat = pd.read_csv(clean_dir / "dim_category.csv")[["category_id", "spend_nature"]]
    fact = fact.merge(dim_cat, on="category_id", how="left")
    return fact, dim_budget


def filter_and_compute_kpis(
    fact: pd.DataFrame,
    dim_budget: pd.DataFrame,
    months: Iterable[str],
    tx_types: Iterable[str],
    categories: Iterable[str],
    channels: Iterable[str],
) -> Tuple[pd.DataFrame, Dict[str, float]]:
    """Apply sidebar selections and compute 4 reactive dashboard KPI metrics."""
    m_list = list(months)
    mask = (
        fact["year_month"].isin(m_list)
        & fact["type"].isin(list(tx_types))
        & fact["category"].isin(list(categories))
        & fact["payment_channel"].isin(list(channels))
    )
    filtered = fact.loc[mask].copy()
    income = float(filtered.loc[filtered["type"] == "Income", "amount"].sum())
    expenses = float(filtered.loc[filtered["type"] == "Expense", "amount"].sum())
    savings = income - expenses
    savings_rate = (savings / income) * 100.0 if income > 0 else 0.0
    period_budget = float(dim_budget.loc[dim_budget["budget_month"].isin(m_list), "budget_limit"].sum())
    budget_util = (expenses / period_budget) * 100.0 if period_budget > 0 else 0.0
    return filtered, {
        "total_income": round(income, 2),
        "total_expenses": round(expenses, 2),
        "net_savings": round(savings, 2),
        "savings_rate_pct": round(savings_rate, 2),
        "period_budget": round(period_budget, 2),
        "budget_utilization_pct": round(budget_util, 2),
    }


def render_app() -> None:
    """Render Streamlit UI with sidebar filters, 4 KPI tiles, 3 reactive charts, and source caption."""
    import matplotlib.pyplot as plt
    import streamlit as st

    st.set_page_config(
        page_title="Personal Expense Tracker & Budget Dashboard",
        page_icon="INR",
        layout="wide",
    )
    st.title("Personal Expense Tracker & Budget Dashboard")
    st.caption(
        "Data Source: Cleaned Star-Schema CSVs (`data/clean/fact_transactions.csv`, `dim_budget.csv`, "
        "`dim_category.csv`, `dim_account.csv`, `dim_date.csv`) — Seeded Synthetic Ledger (Jul–Dec 2026)."
    )

    fact, dim_budget = load_dashboard_data()

    # Sidebar Filters
    st.sidebar.header("Dashboard Filters")
    all_months = sorted(fact["year_month"].unique().tolist())
    sel_months = st.sidebar.multiselect("Select Month(s)", all_months, default=all_months)

    all_types = sorted(fact["type"].unique().tolist())
    sel_types = st.sidebar.multiselect("Transaction Type", all_types, default=all_types)

    all_categories = sorted(fact["category"].unique().tolist())
    sel_categories = st.sidebar.multiselect("Categories", all_categories, default=all_categories)

    all_channels = sorted(fact["payment_channel"].unique().tolist())
    sel_channels = st.sidebar.multiselect("Payment Channel", all_channels, default=all_channels)

    filtered, kpis = filter_and_compute_kpis(
        fact, dim_budget, sel_months, sel_types, sel_categories, sel_channels
    )

    # 4 KPI Tiles
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Income", f"INR {kpis['total_income']:,.2f}")
    c2.metric("Total Expenses", f"INR {kpis['total_expenses']:,.2f}")
    c3.metric("Net Savings", f"INR {kpis['net_savings']:,.2f}", delta=f"{kpis['savings_rate_pct']:.2f}% Rate")
    c4.metric(
        "Budget Utilization",
        f"{kpis['budget_utilization_pct']:.2f}%",
        delta=f"Cap INR {kpis['period_budget']:,.0f}",
        delta_color="inverse" if kpis["budget_utilization_pct"] > 100 else "normal",
    )

    st.divider()

    # 3 Dynamic Charts
    col_a, col_b = st.columns(2)
    exp_only = filtered[filtered["type"] == "Expense"]

    with col_a:
        st.subheader("1. Monthly Expenses vs. Budget Ceiling")
        monthly_exp = exp_only.groupby("year_month")["amount"].sum().reindex(sel_months, fill_value=0.0)
        bgt_map = dim_budget.set_index("budget_month")["budget_limit"]
        fig1, ax1 = plt.subplots(figsize=(6.4, 3.8))
        bar_cols = ["#DC2626" if v > bgt_map.get(m, 38000.0) else "#2563EB" for m, v in monthly_exp.items()]
        ax1.bar(monthly_exp.index, monthly_exp.values, color=bar_cols)
        if sel_months:
            ax1.axhline(38000.0, color="#D97706", linestyle="--", linewidth=1.6, label="INR 38,000 Limit")
            ax1.legend()
        ax1.set_ylabel("Expense (INR)")
        ax1.set_xlabel("Month")
        ax1.spines["top"].set_visible(False)
        ax1.spines["right"].set_visible(False)
        st.pyplot(fig1)
        plt.close(fig1)

    with col_b:
        st.subheader("2. Expenses by Category")
        cat_exp = exp_only.groupby("category")["amount"].sum().sort_values(ascending=True)
        fig2, ax2 = plt.subplots(figsize=(6.4, 3.8))
        if not cat_exp.empty:
            ax2.barh(cat_exp.index, cat_exp.values, color="#0F172A")
        ax2.set_xlabel("Total Spend (INR)")
        ax2.spines["top"].set_visible(False)
        ax2.spines["right"].set_visible(False)
        st.pyplot(fig2)
        plt.close(fig2)

    st.subheader("3. Spending by Payment Channel")
    ch_exp = exp_only.groupby("payment_channel")["amount"].sum().sort_values(ascending=False)
    fig3, ax3 = plt.subplots(figsize=(10.5, 3.2))
    if not ch_exp.empty:
        ax3.bar(ch_exp.index, ch_exp.values, color="#0D9488")
    ax3.set_ylabel("Spend (INR)")
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)
    st.pyplot(fig3)
    plt.close(fig3)

    st.subheader("Filtered Ledger Records")
    st.dataframe(
        filtered[["transaction_id", "date", "type", "category", "payment_channel", "description", "amount"]],
        width="stretch",
    )


if __name__ == "__main__":
    render_app()
