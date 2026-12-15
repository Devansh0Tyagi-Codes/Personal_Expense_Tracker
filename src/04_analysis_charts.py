"""P9 & P7: Compute verified KPIs, statistical diagnostics, 4 analytical charts,
Power BI summary CSVs, and the Star-Schema / Oracle ER architecture diagram.

Assumptions (documented explicitly per Prompt Pack P9):
  1. Monthly budget target is fixed at INR 38,000.00/month across Jul-Dec 2026.
  2. Valid cashback/tax refunds (category 'Other Income') are retained as Income
     inflows; malformed negative/zero/missing rows remain in quarantined_transactions.csv.
  3. Tukey 1.5x IQR upper-fence entries representing recurring Housing & Rent
     obligations are flagged for audit and retained as valid structural living costs.
  4. In a personal expense tracker, Payment Channel (Bank Transfer, Credit Card,
     UPI Wallet, Debit Card) serves as the channel/account grouping analogous to Region.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
REPORTS_DIR = PROJECT_ROOT / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"
POWERBI_DIR = PROJECT_ROOT / "powerbi"
DOCS_DIR = PROJECT_ROOT / "docs"

# Cohesive executive color palette
NAVY = "#0F172A"
SLATE = "#475569"
BORDER = "#CBD5E1"
BG_LIGHT = "#F8FAFC"
EMERALD = "#15803D"
EMERALD_SOFT = "#22C55E"
CRIMSON = "#DC2626"
AMBER = "#D97706"
BLUE = "#2563EB"
TEAL = "#0D9488"
INDIGO = "#4F46E5"


def compute_all_kpis(clean_dir: Path = CLEAN_DIR) -> Dict[str, object]:
    """Compute canonical KPIs, monthly audit, Tukey IQR, and Pearson correlation."""
    fact = pd.read_csv(clean_dir / "fact_transactions.csv")
    dim_budget = pd.read_csv(clean_dir / "dim_budget.csv")
    dim_cat = pd.read_csv(clean_dir / "dim_category.csv")
    dim_acc = pd.read_csv(clean_dir / "dim_account.csv")
    dim_date = pd.read_csv(clean_dir / "dim_date.csv")
    quarantine = pd.read_csv(clean_dir / "quarantined_transactions.csv")
    dq_log = pd.read_csv(clean_dir / "data_quality_log.csv")

    fact_date = fact.merge(dim_date[["date_key", "is_weekend", "is_month_end"]], on="date_key", how="left")
    fact_full = fact_date.merge(dim_cat[["category_id", "spend_nature"]], on="category_id", how="left")

    total_income = float(fact.loc[fact["type"] == "Income", "amount"].sum())
    total_expenses = float(fact.loc[fact["type"] == "Expense", "amount"].sum())
    net_savings = total_income - total_expenses
    savings_rate_pct = round((net_savings / total_income) * 100.0, 2) if total_income > 0 else 0.0
    total_budget = float(dim_budget["budget_limit"].sum())
    overall_budget_util_pct = round((total_expenses / total_budget) * 100.0, 2) if total_budget > 0 else 0.0

    # Monthly summary
    monthly_rows: List[Dict[str, object]] = []
    for _, brow in dim_budget.sort_values("budget_month").iterrows():
        m = brow["budget_month"]
        m_name = brow["month_name"]
        limit = float(brow["budget_limit"])
        sub = fact[fact["year_month"] == m]
        inc = float(sub.loc[sub["type"] == "Income", "amount"].sum())
        exp = float(sub.loc[sub["type"] == "Expense", "amount"].sum())
        sav = inc - exp
        sav_rate = round((sav / inc) * 100.0, 2) if inc > 0 else 0.0
        var = round(limit - exp, 2)
        util = round((exp / limit) * 100.0, 2) if limit > 0 else 0.0
        if exp > limit:
            status = "EXCEEDED"
        elif util >= 80.0:
            status = "NEAR LIMIT"
        else:
            status = "WITHIN BUDGET"
        monthly_rows.append(
            {
                "year_month": m,
                "month_name": m_name,
                "monthly_income": round(inc, 2),
                "monthly_expenses": round(exp, 2),
                "monthly_savings": round(sav, 2),
                "savings_rate_pct": sav_rate,
                "budget_limit": round(limit, 2),
                "budget_variance": var,
                "utilization_pct": util,
                "budget_status": status,
            }
        )
    monthly_df = pd.DataFrame(monthly_rows)

    # Category summary (Expenses)
    exp_df = fact_full[fact_full["type"] == "Expense"].copy()
    cat_grp = (
        exp_df.groupby(["category_id", "category", "spend_nature"], as_index=False)
        .agg(tx_count=("transaction_id", "count"), total_spend=("amount", "sum"), avg_spend=("amount", "mean"))
        .sort_values("total_spend", ascending=False)
        .reset_index(drop=True)
    )
    cat_grp["share_pct"] = ((cat_grp["total_spend"] / total_expenses) * 100.0).round(2)
    cat_grp["avg_spend"] = cat_grp["avg_spend"].round(2)

    # Payment Channel summary
    acc_grp = (
        fact.groupby(["account_id", "payment_channel"], as_index=False)
        .agg(
            total_tx=("transaction_id", "count"),
            total_inflow=("amount", lambda s: float(s[fact.loc[s.index, "type"] == "Income"].sum())),
            total_expense=("amount", lambda s: float(s[fact.loc[s.index, "type"] == "Expense"].sum())),
        )
        .sort_values("total_expense", ascending=False)
        .reset_index(drop=True)
    )
    acc_grp["expense_share_pct"] = ((acc_grp["total_expense"] / total_expenses) * 100.0).round(2)

    # Tukey 1.5x IQR Outlier Detection on expense amounts
    exp_amounts = exp_df["amount"].astype(float)
    q1 = float(exp_amounts.quantile(0.25))
    q3 = float(exp_amounts.quantile(0.75))
    iqr = q3 - q1
    upper_fence = round(q3 + 1.5 * iqr, 2)
    lower_fence = round(q1 - 1.5 * iqr, 2)
    outliers_df = exp_df[exp_df["amount"] > upper_fence].copy()
    outlier_cats = outliers_df["category"].value_counts().to_dict()

    # Pearson r correlation: Monthly Shopping vs Monthly Total Expenses; Discretionary vs Monthly Total Expenses
    shop_by_month = (
        exp_df[exp_df["category"] == "Shopping"]
        .groupby("year_month")["amount"]
        .sum()
        .reindex(monthly_df["year_month"], fill_value=0.0)
    )
    disc_by_month = (
        exp_df[exp_df["spend_nature"] == "Discretionary"]
        .groupby("year_month")["amount"]
        .sum()
        .reindex(monthly_df["year_month"], fill_value=0.0)
    )
    shopping_r = round(float(np.corrcoef(shop_by_month.values, monthly_df["monthly_expenses"].values)[0, 1]), 4)
    discretionary_r = round(float(np.corrcoef(disc_by_month.values, monthly_df["monthly_expenses"].values)[0, 1]), 4)

    # Refund & Month-End diagnostics
    refunds = fact[fact["category"] == "Other Income"]
    month_end_exp = fact_date[(fact_date["is_month_end"] == 1) & (fact_date["type"] == "Expense")]

    return {
        "period": "Jul 2026 - Dec 2026",
        "total_transactions": int(len(fact)),
        "income_transactions": int((fact["type"] == "Income").sum()),
        "expense_transactions": int((fact["type"] == "Expense").sum()),
        "quarantined_rows": int(len(quarantine)),
        "dq_rules_logged": int(len(dq_log)),
        "total_income": round(total_income, 2),
        "total_expenses": round(total_expenses, 2),
        "net_savings": round(net_savings, 2),
        "savings_rate_pct": savings_rate_pct,
        "monthly_budget_limit": float(dim_budget["budget_limit"].iloc[0]),
        "total_6m_budget": round(total_budget, 2),
        "overall_budget_utilization_pct": overall_budget_util_pct,
        "over_budget_months": monthly_df.loc[monthly_df["budget_status"] == "EXCEEDED", "year_month"].tolist(),
        "near_limit_months": monthly_df.loc[monthly_df["budget_status"] == "NEAR LIMIT", "year_month"].tolist(),
        "within_budget_months": monthly_df.loc[monthly_df["budget_status"] == "WITHIN BUDGET", "year_month"].tolist(),
        "best_savings_month": str(monthly_df.sort_values("savings_rate_pct", ascending=False).iloc[0]["year_month"]),
        "best_savings_rate_pct": float(monthly_df["savings_rate_pct"].max()),
        "highest_expense_month": str(monthly_df.sort_values("monthly_expenses", ascending=False).iloc[0]["year_month"]),
        "highest_expense_amount": float(monthly_df["monthly_expenses"].max()),
        "top_expense_category": str(cat_grp.iloc[0]["category"]),
        "top_expense_category_amount": float(cat_grp.iloc[0]["total_spend"]),
        "top_expense_category_share_pct": float(cat_grp.iloc[0]["share_pct"]),
        "tukey_iqr": {
            "q1": round(q1, 2),
            "q3": round(q3, 2),
            "iqr": round(iqr, 2),
            "lower_fence": lower_fence,
            "upper_fence": upper_fence,
            "outlier_count": int(len(outliers_df)),
            "outlier_categories": {str(k): int(v) for k, v in outlier_cats.items()},
        },
        "correlations": {
            "shopping_vs_monthly_expense_r": shopping_r,
            "discretionary_vs_monthly_expense_r": discretionary_r,
        },
        "edge_cases": {
            "cashback_refund_count": int(len(refunds)),
            "cashback_refund_total": round(float(refunds["amount"].sum()), 2),
            "month_end_expense_count": int(len(month_end_exp)),
            "month_end_expense_total": round(float(month_end_exp["amount"].sum()), 2),
        },
        "monthly_summary": monthly_rows,
        "category_summary": cat_grp.to_dict(orient="records"),
        "channel_summary": acc_grp.to_dict(orient="records"),
    }


def export_powerbi_csvs(clean_dir: Path, pbi_dir: Path, kpis: Dict[str, object]) -> None:
    """Export clean Star-Schema and pre-aggregated CSVs for Power BI Desktop ingestion."""
    pbi_dir.mkdir(parents=True, exist_ok=True)
    for fname in ["fact_transactions.csv", "dim_date.csv", "dim_category.csv", "dim_account.csv", "dim_budget.csv"]:
        pd.read_csv(clean_dir / fname).to_csv(pbi_dir / fname, index=False)

    pd.DataFrame(kpis["monthly_summary"]).to_csv(pbi_dir / "monthly_summary.csv", index=False)
    pd.DataFrame(kpis["category_summary"]).to_csv(pbi_dir / "category_summary.csv", index=False)

    fact = pd.read_csv(clean_dir / "fact_transactions.csv")
    mc = (
        fact[fact["type"] == "Expense"]
        .groupby(["year_month", "month_name", "category"], as_index=False)["amount"]
        .sum()
        .rename(columns={"amount": "total_spend"})
    )
    mc.to_csv(pbi_dir / "monthly_category_breakdown.csv", index=False)


def render_charts(kpis: Dict[str, object], charts_dir: Path = CHARTS_DIR) -> List[str]:
    """Generate 4 titled analytical charts saved as high-DPI PNG files."""
    charts_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.edgecolor": BORDER,
            "axes.linewidth": 0.9,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
        }
    )

    mdf = pd.DataFrame(kpis["monthly_summary"])
    cdf = pd.DataFrame(kpis["category_summary"])
    adf = pd.DataFrame(kpis["channel_summary"])

    saved: List[str] = []

    # ------------------------------------------------------------------
    # Chart 1: Monthly Income vs. Expense Trend & Budget Ceiling
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=180)
    x = np.arange(len(mdf))
    w = 0.36
    bars_inc = ax.bar(x - w / 2, mdf["monthly_income"], width=w, color=EMERALD, label="Monthly Income (INR)", zorder=3)
    exp_colors = [CRIMSON if st == "EXCEEDED" else BLUE for st in mdf["budget_status"]]
    bars_exp = ax.bar(x + w / 2, mdf["monthly_expenses"], width=w, color=exp_colors, label="Monthly Expenses (INR)", zorder=3)
    ax.axhline(38000.0, color=AMBER, linestyle="--", linewidth=2.0, zorder=4, label="Monthly Budget Ceiling (INR 38,000)")
    ax.plot(x + w / 2, mdf["monthly_expenses"], color=NAVY, marker="o", linewidth=1.6, zorder=5, label="Expense Trend")

    for b in bars_inc:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 900, f"{h/1000:.1f}k", ha="center", va="bottom", fontsize=8.5, color=EMERALD, fontweight="bold")
    for b, st in zip(bars_exp, mdf["budget_status"]):
        h = b.get_height()
        c = CRIMSON if st == "EXCEEDED" else NAVY
        # Offset label below top when bar top sits just under the 38,000 dashed budget line
        if 34000 <= h <= 38500:
            ax.text(b.get_x() + b.get_width() / 2, h - 2400, f"{h/1000:.2f}k", ha="center", va="top", fontsize=8.0, color="white", fontweight="bold")
        else:
            ax.text(b.get_x() + b.get_width() / 2, h + 1100, f"{h/1000:.1f}k", ha="center", va="bottom", fontsize=8.5, color=c, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(mdf["month_name"], fontsize=10, color=NAVY)
    ax.set_ylim(0, 74000)
    ax.set_ylabel("Amount (INR)", fontsize=10.5, fontweight="bold", color=NAVY)
    ax.set_xlabel("Calendar Month (Jul 2026 - Dec 2026)", fontsize=10.5, fontweight="bold", color=NAVY)
    ax.set_title("Monthly Income vs. Expenses Against INR 38,000 Budget Ceiling", fontsize=13, fontweight="bold", color=NAVY, pad=14)
    ax.grid(axis="y", linestyle=":", alpha=0.6, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", frameon=True, facecolor=BG_LIGHT, edgecolor=BORDER, fontsize=8.5, ncol=2)
    fig.tight_layout()
    p1 = charts_dir / "01_monthly_income_expense_trend.png"
    fig.savefig(p1, dpi=180)
    plt.close(fig)
    saved.append(str(p1))

    # ------------------------------------------------------------------
    # Chart 2: Spending by Payment Channel (Channel Equivalent of Region)
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(8.8, 4.8), dpi=180)
    adf_sorted = adf.sort_values("total_expense", ascending=True)
    ch_colors = [TEAL, BLUE, INDIGO, NAVY][: len(adf_sorted)]
    bars = ax.barh(adf_sorted["payment_channel"], adf_sorted["total_expense"], color=ch_colors, height=0.55, zorder=3)
    for bar, (_, r) in zip(bars, adf_sorted.iterrows()):
        w_val = bar.get_width()
        ax.text(
            w_val + 1200,
            bar.get_y() + bar.get_height() / 2,
            f"INR {w_val:,.0f} ({r['expense_share_pct']:.1f}% | {int(r['total_tx'])} tx)",
            va="center",
            fontsize=9.5,
            fontweight="bold",
            color=NAVY,
        )
    ax.set_xlim(0, 108000)
    ax.set_xlabel("Total Expense Outflow (INR)", fontsize=10.5, fontweight="bold", color=NAVY)
    ax.set_ylabel("Payment Channel (dim_account)", fontsize=10.5, fontweight="bold", color=NAVY)
    ax.set_title("Expense Distribution & Transaction Volume by Payment Channel", fontsize=13, fontweight="bold", color=NAVY, pad=14)
    ax.grid(axis="x", linestyle=":", alpha=0.6, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    p2 = charts_dir / "02_by_payment_channel.png"
    fig.savefig(p2, dpi=180)
    plt.close(fig)
    saved.append(str(p2))

    # ------------------------------------------------------------------
    # Chart 3: Category Spend Breakdown (Horizontal Bar + Donut Pie)
    # ------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 5.2), dpi=180, gridspec_kw={"width_ratios": [1.25, 1.0]})
    cdf_asc = cdf.sort_values("total_spend", ascending=True)
    palette = ["#94A3B8", "#38BDF8", "#818CF8", "#14B8A6", "#64748B", "#F59E0B", "#2563EB", "#0F172A"]
    bars = ax1.barh(cdf_asc["category"], cdf_asc["total_spend"], color=palette, height=0.62, zorder=3)
    for bar, (_, r) in zip(bars, cdf_asc.iterrows()):
        w_val = bar.get_width()
        ax1.text(w_val + 1100, bar.get_y() + bar.get_height() / 2, f"INR {w_val:,.0f} ({r['share_pct']:.1f}%)", va="center", fontsize=8.5, color=NAVY, fontweight="bold")
    ax1.set_xlim(0, 105000)
    ax1.set_xlabel("Total Spend (INR)", fontsize=10, fontweight="bold", color=NAVY)
    ax1.set_title("Expense Spend by Category (INR)", fontsize=11.5, fontweight="bold", color=NAVY, pad=10)
    ax1.grid(axis="x", linestyle=":", alpha=0.6, zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Donut / Pie view (fulfills Col G "category pie")
    cdf_desc = cdf.sort_values("total_spend", ascending=False)
    pie_colors = ["#0F172A", "#2563EB", "#F59E0B", "#64748B", "#14B8A6", "#818CF8", "#38BDF8", "#94A3B8"]
    wedges, texts, autotexts = ax2.pie(
        cdf_desc["total_spend"],
        labels=None,
        autopct=lambda p: f"{p:.1f}%" if p >= 6.0 else "",
        pctdistance=0.76,
        startangle=140,
        colors=pie_colors,
        wedgeprops={"width": 0.48, "edgecolor": "white", "linewidth": 1.8},
    )
    for at in autotexts:
        at.set_color("white")
        at.set_fontsize(8.5)
        at.set_fontweight("bold")
    ax2.text(0, 0.05, "INR 2.28L", ha="center", va="center", fontsize=12, fontweight="bold", color=NAVY)
    ax2.text(0, -0.14, "Total Spend", ha="center", va="center", fontsize=8.5, color=SLATE)
    ax2.legend(wedges, cdf_desc["category"], loc="center left", bbox_to_anchor=(0.94, 0.5), frameon=False, fontsize=8.2)
    ax2.set_title("Category Share Breakdown (%)", fontsize=11.5, fontweight="bold", color=NAVY, pad=10)

    fig.suptitle("Personal Expense Category Composition (Jul 2026 - Dec 2026)", fontsize=13.5, fontweight="bold", color=NAVY, y=0.98)
    fig.tight_layout(rect=[0, 0, 0.96, 0.94])
    p3 = charts_dir / "03_by_category.png"
    fig.savefig(p3, dpi=180)
    plt.close(fig)
    saved.append(str(p3))

    # ------------------------------------------------------------------
    # Chart 4: Problem Area - Budget Breaches & Discretionary Spike
    # ------------------------------------------------------------------
    fact = pd.read_csv(CLEAN_DIR / "fact_transactions.csv")
    shop_m = (
        fact[(fact["type"] == "Expense") & (fact["category"] == "Shopping")]
        .groupby("year_month")["amount"]
        .sum()
        .reindex(mdf["year_month"], fill_value=0.0)
    )

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.9), dpi=180)
    var_colors = [CRIMSON if v < 0 else (AMBER if st == "NEAR LIMIT" else EMERALD) for v, st in zip(mdf["budget_variance"], mdf["budget_status"])]
    vb = ax1.bar(mdf["month_name"], mdf["budget_variance"], color=var_colors, width=0.55, zorder=3)
    ax1.axhline(0, color=NAVY, linewidth=1.2, zorder=4)
    for bar in vb:
        val = bar.get_height()
        offset = 350 if val >= 0 else -500
        va = "bottom" if val >= 0 else "top"
        ax1.text(bar.get_x() + bar.get_width() / 2, val + offset, f"{val:+,.0f}", ha="center", va=va, fontsize=8.5, fontweight="bold", color=NAVY)
    ax1.set_ylim(-7500, 10200)
    ax1.set_ylabel("Budget Variance (Limit - Expenses, INR)", fontsize=9.8, fontweight="bold", color=NAVY)
    ax1.set_xlabel("Month", fontsize=10, fontweight="bold", color=NAVY)
    ax1.set_title("Monthly Budget Surplus (+) vs. Breach (-)", fontsize=11.5, fontweight="bold", color=NAVY, pad=10)
    ax1.grid(axis="y", linestyle=":", alpha=0.6, zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Scatter / Co-movement of Shopping vs Total Monthly Expense
    r_val = kpis["correlations"]["shopping_vs_monthly_expense_r"]
    ax2.scatter(shop_m.values, mdf["monthly_expenses"].values, s=110, color=[CRIMSON if st == "EXCEEDED" else EMERALD for st in mdf["budget_status"]], edgecolor=NAVY, zorder=4)
    m_slope, b_int = np.polyfit(shop_m.values, mdf["monthly_expenses"].values, 1)
    xs = np.linspace(shop_m.min() - 400, shop_m.max() + 400, 50)
    ax2.plot(xs, m_slope * xs + b_int, color=BLUE, linestyle="--", linewidth=1.8, label=f"Linear Fit (r = {r_val:.3f})", zorder=3)
    ax2.axhline(38000, color=AMBER, linestyle=":", linewidth=1.6, label="INR 38,000 Cap", zorder=2)
    for m_lbl, sx, ty in zip(mdf["month_name"], shop_m.values, mdf["monthly_expenses"].values):
        ax2.annotate(m_lbl.split()[0], (sx, ty), textcoords="offset points", xytext=(6, 5), fontsize=8.5, fontweight="bold", color=NAVY)
    ax2.set_xlabel("Monthly Shopping Spend (INR)", fontsize=9.8, fontweight="bold", color=NAVY)
    ax2.set_ylabel("Total Monthly Expenses (INR)", fontsize=9.8, fontweight="bold", color=NAVY)
    ax2.set_title("Shopping Surge Driving Budget Breaches", fontsize=11.5, fontweight="bold", color=NAVY, pad=10)
    ax2.grid(True, linestyle=":", alpha=0.5, zorder=0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="upper left", frameon=True, facecolor=BG_LIGHT, edgecolor=BORDER, fontsize=8.5)

    fig.suptitle("Budget Breach Diagnostics & Discretionary Driver Analysis", fontsize=13.5, fontweight="bold", color=NAVY, y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    p4 = charts_dir / "04_problem_budget_breaches.png"
    fig.savefig(p4, dpi=180)
    plt.close(fig)
    saved.append(str(p4))

    return saved


def render_er_star_schema(out_path: Path = DOCS_DIR / "er_star_schema.png") -> str:
    """Render a crisp 5-table Star Schema & Oracle PL/SQL Architecture diagram."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(13.5, 7.6), dpi=180)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    # Title banner
    ax.text(2.2, 95.5, "Star-Schema (SQLite / Power BI) & Oracle PL/SQL ER Architecture", fontsize=15.5, fontweight="bold", color=NAVY)
    ax.text(2.2, 92.2, "Personal Expense Tracker and Budget Dashboard (Project No. 9) | Devansh Tyagi | Jul - Dec 2026", fontsize=9.8, color=SLATE)
    ax.plot([2.2, 97.8], [90.2, 90.2], color=EMERALD, linewidth=2.2)

    # Outer containers
    left_panel = patches.FancyBboxPatch((2.0, 4.0), 61.0, 84.0, boxstyle="round,pad=0.6,rounding_size=1.5", facecolor="#F8FAFC", edgecolor=BORDER, linewidth=1.3)
    right_panel = patches.FancyBboxPatch((65.0, 4.0), 33.0, 84.0, boxstyle="round,pad=0.6,rounding_size=1.5", facecolor="#F8FAFC", edgecolor=BORDER, linewidth=1.3)
    ax.add_patch(left_panel)
    ax.add_patch(right_panel)

    ax.text(4.0, 84.5, "1. 5-Table Star Schema (sql/schema.sql & Power BI Model)", fontsize=11.2, fontweight="bold", color=NAVY)
    ax.text(67.0, 84.5, "2. Oracle SQL & PL/SQL Layer (oracle/)", fontsize=11.2, fontweight="bold", color=NAVY)

    def draw_table(x, y, w, h, title, header_color, rows):
        box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=1.0", facecolor="white", edgecolor=header_color, linewidth=1.5, zorder=3)
        ax.add_patch(box)
        hdr = patches.FancyBboxPatch((x, y + h - 5.2), w, 5.2, boxstyle="round,pad=0.2,rounding_size=0.8", facecolor=header_color, edgecolor=header_color, linewidth=1.0, zorder=4)
        ax.add_patch(hdr)
        ax.text(x + 1.0, y + h - 3.3, title, fontsize=8.8, fontweight="bold", color="white", zorder=5)
        yy = y + h - 8.3
        for r_txt, bold in rows:
            ax.text(x + 1.0, yy, r_txt, fontsize=7.6, fontweight="bold" if bold else "normal", color=NAVY if bold else SLATE, zorder=5)
            yy -= 3.35

    # Star Schema Dimension & Fact boxes
    draw_table(4.0, 52.0, 22.0, 27.5, "dim_date [DIM 1 | 184 rows]", NAVY, [
        ("PK date_key : INT (YYYYMMDD)", True),
        ("UQ date : TEXT (YYYY-MM-DD)", False),
        ("year_month : TEXT", False),
        ("month_name / quarter : TEXT", False),
        ("is_weekend : 0/1", False),
        ("is_month_end : 0/1 (Boundary)", True),
    ])

    draw_table(4.0, 12.0, 22.0, 26.5, "dim_budget [DIM 1 | 6 rows]", NAVY, [
        ("PK budget_id : INT", True),
        ("UQ budget_month : CHAR(7)", True),
        ("month_name : TEXT", False),
        ("budget_limit : INR 38,000.00", False),
        ("CHECK (budget_limit > 0)", False),
    ])

    draw_table(39.0, 52.0, 22.0, 26.5, "dim_category [DIM 1 | 12 rows]", NAVY, [
        ("PK category_id : CAT-01..12", True),
        ("UQ category_name : TEXT", True),
        ("category_type : Income|Expense", False),
        ("spend_nature : Fixed|Var|Disc", False),
    ])

    draw_table(39.0, 12.0, 22.0, 26.5, "dim_account [DIM 1 | 4 rows]", NAVY, [
        ("PK account_id : ACC-*", True),
        ("account_name : TEXT", False),
        ("UQ payment_channel : TEXT", True),
        ("status : Active | Inactive", False),
    ])

    draw_table(26.5, 25.5, 19.0, 44.0, "fact_transactions [FACT * | 67]", EMERALD, [
        ("PK transaction_id : TEXT", True),
        ("FK date_key -> dim_date", True),
        ("FK year_month -> dim_budget", True),
        ("FK category_id -> dim_category", True),
        ("FK account_id -> dim_account", True),
        ("type : Income | Expense", False),
        ("description : TEXT", False),
        ("amount : REAL (> 0)", True),
        ("is_recurring : Yes | No", False),
    ])

    # Connector arrows (1:*)
    arrow_kw = dict(arrowstyle="-|>", color=EMERALD, lw=1.7, mutation_scale=12)
    ax.annotate("", xy=(26.3, 62.0), xytext=(22.0, 62.0), arrowprops=arrow_kw, zorder=6)  # wait adjust x!
    # Clean non-overlapping coordinate layout:
    # Let's redraw connector lines properly from dim boxes to fact box!
    plt.close(fig)

    # Re-create with cleanly spaced coordinates so fact box sits in center with zero overlap
    fig, ax = plt.subplots(figsize=(14.0, 7.8), dpi=180)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    ax.text(2.0, 95.5, "Star-Schema (SQLite / Power BI) & Oracle PL/SQL ER Architecture", fontsize=15.5, fontweight="bold", color=NAVY)
    ax.text(2.0, 92.2, "Personal Expense Tracker and Budget Dashboard (Project No. 9) | Devansh Tyagi (Roll No: 2500320100441 | CSE-15) | Jul - Dec 2026", fontsize=9.4, color=SLATE)
    ax.plot([2.0, 98.0], [90.2, 90.2], color=EMERALD, linewidth=2.2)

    ax.add_patch(patches.FancyBboxPatch((2.0, 4.0), 63.0, 84.0, boxstyle="round,pad=0.5,rounding_size=1.5", facecolor="#F8FAFC", edgecolor=BORDER, linewidth=1.3))
    ax.add_patch(patches.FancyBboxPatch((67.0, 4.0), 31.0, 84.0, boxstyle="round,pad=0.5,rounding_size=1.5", facecolor="#F8FAFC", edgecolor=BORDER, linewidth=1.3))

    ax.text(3.5, 84.5, "1. 5-Table Star Schema (sql/schema.sql & Power BI Model)", fontsize=11.0, fontweight="bold", color=NAVY)
    ax.text(68.5, 84.5, "2. Oracle SQL & PL/SQL Layer (oracle/)", fontsize=11.0, fontweight="bold", color=NAVY)

    def box_tbl(x, y, w, h, title, hdr_col, rows):
        ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15,rounding_size=0.9", facecolor="white", edgecolor=hdr_col, linewidth=1.5, zorder=3))
        ax.add_patch(patches.FancyBboxPatch((x, y + h - 4.8), w, 4.8, boxstyle="round,pad=0.15,rounding_size=0.7", facecolor=hdr_col, edgecolor=hdr_col, linewidth=1.0, zorder=4))
        ax.text(x + 0.9, y + h - 3.1, title, fontsize=8.3, fontweight="bold", color="white", zorder=5)
        yy = y + h - 7.8
        for txt, b in rows:
            ax.text(x + 0.9, yy, txt, fontsize=7.3, fontweight="bold" if b else "normal", color=NAVY if b else SLATE, zorder=5)
            yy -= 3.25

    # Left dims (x=3.5..20.5), Center fact (x=24.5..44.0), Right dims (x=48.0..63.5)
    box_tbl(3.5, 51.0, 17.0, 29.0, "dim_date [1 | 184]", NAVY, [
        ("PK date_key : INT", True),
        ("UQ date : YYYY-MM-DD", False),
        ("year_month : CHAR(7)", False),
        ("quarter / month_name", False),
        ("is_weekend : 0 | 1", False),
        ("is_month_end : 0 | 1", True),
    ])
    box_tbl(3.5, 13.0, 17.0, 25.0, "dim_budget [1 | 6]", NAVY, [
        ("PK budget_id : INT", True),
        ("UQ budget_month : CHAR(7)", True),
        ("month_name : TEXT", False),
        ("budget_limit : INR 38,000", False),
        ("CHECK (budget_limit > 0)", False),
    ])
    box_tbl(24.5, 22.0, 19.5, 48.0, "fact_transactions [* | 67]", EMERALD, [
        ("PK transaction_id : TEXT", True),
        ("FK date_key -> dim_date", True),
        ("FK year_month -> dim_budget", True),
        ("FK category_id -> dim_cat", True),
        ("FK account_id -> dim_acc", True),
        ("type : Income | Expense", False),
        ("category / payment_channel", False),
        ("description : TEXT", False),
        ("amount : REAL (> 0)", True),
        ("is_recurring : Yes | No", False),
    ])
    box_tbl(47.8, 51.0, 15.8, 25.0, "dim_category [1 | 12]", NAVY, [
        ("PK category_id : CAT-*", True),
        ("UQ category_name", True),
        ("category_type : Inc|Exp", False),
        ("spend_nature : Fixed|Var", False),
    ])
    box_tbl(47.8, 13.0, 15.8, 25.0, "dim_account [1 | 4]", NAVY, [
        ("PK account_id : ACC-*", True),
        ("account_name : TEXT", False),
        ("UQ payment_channel", True),
        ("status : Active|Inactive", False),
    ])

    # Crisp 1:* arrows between dims and fact
    akw = dict(arrowstyle="-|>", color=EMERALD, lw=1.8, mutation_scale=13)
    ax.annotate("", xy=(24.3, 59.0), xytext=(20.7, 63.0), arrowprops=akw, zorder=6)
    ax.text(21.4, 63.0, "1:*", fontsize=8.0, fontweight="bold", color=EMERALD)

    ax.annotate("", xy=(24.3, 35.0), xytext=(20.7, 27.0), arrowprops=akw, zorder=6)
    ax.text(21.4, 33.5, "1:*", fontsize=8.0, fontweight="bold", color=EMERALD)

    ax.annotate("", xy=(44.2, 56.0), xytext=(47.6, 61.0), arrowprops=akw, zorder=6)
    ax.text(44.8, 61.0, "1:*", fontsize=8.0, fontweight="bold", color=EMERALD)

    ax.annotate("", xy=(44.2, 34.0), xytext=(47.6, 26.0), arrowprops=akw, zorder=6)
    ax.text(45.5, 32.2, "1:*", fontsize=8.0, fontweight="bold", color=EMERALD)

    ax.text(3.5, 6.8, "SQLite View: v_monthly_budget_summary | Quarantine Log: quarantined_transactions.csv (4 rows) | data_quality_log.csv", fontsize=7.8, fontweight="bold", color=NAVY)

    # Right side: Oracle DDL + Views + PL/SQL
    box_tbl(68.5, 55.0, 13.5, 25.0, "DIM_BUDGET [Oracle]", NAVY, [
        ("PK BUDGET_ID NUMBER", True),
        ("UQ BUDGET_MONTH", True),
        ("BUDGET_LIMIT > 0", False),
    ])
    box_tbl(83.5, 50.0, 13.5, 30.0, "FACT_TX [Oracle]", EMERALD, [
        ("PK TRANSACTION_ID", True),
        ("TX_DATE DATE", False),
        ("FK YEAR_MONTH", True),
        ("AMOUNT NUMBER > 0", True),
    ])
    ax.annotate("", xy=(83.3, 66.0), xytext=(82.1, 66.0), arrowprops=akw, zorder=6)

    # Oracle highlights card
    ax.add_patch(patches.FancyBboxPatch((68.5, 8.0), 28.5, 38.0, boxstyle="round,pad=0.3,rounding_size=1.0", facecolor="white", edgecolor=BORDER, linewidth=1.2, zorder=3))
    ax.text(70.0, 42.5, "Oracle SQL & PL/SQL Controls", fontsize=9.2, fontweight="bold", color=NAVY, zorder=4)
    bullets = [
        "• SET DEFINE OFF; protects '&' in categories",
        "• TO_DATE('YYYY-MM-DD') date parsing",
        "• Views: V_MONTHLY_BUDGET_SUMMARY",
        "  & V_CATEGORY_EXPENSE_SHARE (NVL)",
        "• PL/SQL: check_monthly_budget(p_month)",
        "• Flags Aug (-4.7k), Oct (-3.7k), Dec (-5.7k)",
        "  as EXCEEDED; Jul/Nov NEAR LIMIT; Sep OK",
        "• Window SQL: LAG() MoM + SUM() OVER ()",
        "• 67/67 row parity checked by test_pipeline.py",
    ]
    yy = 38.5
    for b in bullets:
        ax.text(70.0, yy, b, fontsize=7.5, color=SLATE, zorder=4)
        yy -= 3.4

    fig.tight_layout()
    fig.savefig(out_path, dpi=180)
    plt.close(fig)
    return str(out_path)


if __name__ == "__main__":
    kpis = compute_all_kpis()
    (REPORTS_DIR / "kpis.json").write_text(json.dumps(kpis, indent=2), encoding="utf-8")
    export_powerbi_csvs(CLEAN_DIR, POWERBI_DIR, kpis)
    chart_paths = render_charts(kpis)
    er_path = render_er_star_schema()
    print(
        f"KPIs exported to reports/kpis.json | Income=INR {kpis['total_income']:,.2f}, "
        f"Expenses=INR {kpis['total_expenses']:,.2f}, Savings=INR {kpis['net_savings']:,.2f} "
        f"({kpis['savings_rate_pct']}%), Over Budget={kpis['over_budget_months']}. "
        f"Generated {len(chart_paths)} charts + {er_path}."
    )
