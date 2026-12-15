"""P6: Multi-table Pandas cleaning & Star-Schema builder with zero silent drops.

Reads `data/raw/*.csv`, applies auditable cleaning and keyword-based category
imputation, quarantines invalid/non-positive/bad-date entries to
`data/clean/quarantined_transactions.csv`, exports 5 normalized Star-Schema CSVs
into `data/clean/`, and writes `data/clean/data_quality_log.csv` +
`reports/data_quality_log.csv` with columns (issue, rule_applied, rows_affected).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
REPORTS_DIR = PROJECT_ROOT / "reports"

CANONICAL_CATEGORIES: Dict[str, str] = {
    "salary": "Salary",
    "freelance": "Freelance",
    "investment": "Investment",
    "other income": "Other Income",
    "housing & rent": "Housing & Rent",
    "utilities & bills": "Utilities & Bills",
    "food & dining": "Food & Dining",
    "transportation": "Transportation",
    "education": "Education",
    "shopping": "Shopping",
    "healthcare": "Healthcare",
    "entertainment": "Entertainment",
}

EXPENSE_KEYWORDS: List[Tuple[Tuple[str, ...], str]] = [
    (("rent", "apartment", "lease"), "Housing & Rent"),
    (("electricity", "water", "fiber", "broadband", "gas", "mobile", "postpaid"), "Utilities & Bills"),
    (("grocery", "groceries", "dining", "lunch", "dinner", "cafe", "pizza", "sweet"), "Food & Dining"),
    (("metro", "petrol", "fuel", "cab", "train", "bus", "servicing"), "Transportation"),
    (("book", "course", "workshop", "exam", "certification", "cloud"), "Education"),
    (("pharmacy", "clinic", "dental", "medicine", "medicines", "eye", "blood", "physio"), "Healthcare"),
    (("movie", "cinema", "concert", "streaming", "show", "bowling", "gaming"), "Entertainment"),
    (("shirt", "earbuds", "backpack", "lamp", "wear", "gifts", "sneakers", "jacket"), "Shopping"),
]

INCOME_KEYWORDS: List[Tuple[Tuple[str, ...], str]] = [
    (("salary", "payroll"), "Salary"),
    (("freelance", "consulting", "scraping", "etl", "audit"), "Freelance"),
    (("dividend", "interest", "mutual fund", "equity"), "Investment"),
    (("refund", "cashback", "reimbursement"), "Other Income"),
]


def parse_amount_series(series: pd.Series) -> pd.Series:
    """Strip currency symbols (₹, INR, $), commas, and spaces before numeric conversion."""
    cleaned = (
        series.astype("string")
        .fillna("")
        .str.replace(r"(?i)inr", "", regex=True)
        .str.replace(r"[₹$,\s]", "", regex=True)
        .str.strip()
    )
    return pd.to_numeric(cleaned, errors="coerce")


def normalize_category(raw_cat: object, description: object, tx_type: str) -> Tuple[str, bool]:
    """Normalize category text or impute blank categories using description keywords."""
    text = "" if pd.isna(raw_cat) else " ".join(str(raw_cat).strip().split())
    if text and text.lower() not in {"nan", "none", "null", "na"}:
        canonical = CANONICAL_CATEGORIES.get(text.lower(), text.title())
        return canonical, False

    desc_lower = ("" if pd.isna(description) else str(description)).lower()
    keyword_rules = INCOME_KEYWORDS if tx_type == "Income" else EXPENSE_KEYWORDS
    for keywords, target_cat in keyword_rules:
        if any(kw in desc_lower for kw in keywords):
            return target_cat, True
    return ("Other Income" if tx_type == "Income" else "Uncategorised"), True


def build_dim_date(start_date: str = "2026-07-01", end_date: str = "2026-12-31") -> pd.DataFrame:
    """Construct continuous calendar dimension including is_weekend & is_month_end flags."""
    dates = pd.date_range(start=start_date, end=end_date, freq="D")
    return pd.DataFrame(
        {
            "date_key": dates.strftime("%Y%m%d").astype(int),
            "date": dates.strftime("%Y-%m-%d"),
            "year": dates.year,
            "quarter": "Q" + dates.quarter.astype(str),
            "month_num": dates.month,
            "year_month": dates.strftime("%Y-%m"),
            "month_name": dates.strftime("%b %Y"),
            "day_of_week": dates.strftime("%a"),
            "is_weekend": (dates.day_of_week >= 5).astype(int),
            "is_month_end": dates.is_month_end.astype(int),
        }
    )


def clean_star_schema(
    raw_dir: Path = RAW_DIR,
    clean_dir: Path = CLEAN_DIR,
    reports_dir: Path = REPORTS_DIR,
) -> Dict[str, object]:
    """Run audited Star-Schema cleaning pipeline and write clean CSVs + quality log."""
    clean_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)
    dq_log: List[Dict[str, object]] = []

    # 1. Clean Category Dimension
    raw_cat = pd.read_csv(raw_dir / "raw_categories.csv")
    cat_df = raw_cat.copy()
    cat_df["category_id"] = cat_df["category_id"].astype(str).str.strip()
    cat_df["category_name"] = [
        CANONICAL_CATEGORIES.get(" ".join(str(v).strip().split()).lower(), " ".join(str(v).strip().split()).title())
        for v in cat_df["category_name"]
    ]
    cat_df["category_type"] = cat_df["category_type"].astype(str).str.strip().str.title()
    cat_df["spend_nature"] = cat_df["spend_nature"].astype(str).str.strip()
    cat_name_or_type_fixes = int(
        (
            (raw_cat["category_name"].astype(str) != cat_df["category_name"].astype(str))
            | (raw_cat["category_type"].astype(str) != cat_df["category_type"].astype(str))
        ).sum()
    )
    dq_log.append(
        {
            "issue": "Inconsistent casing/whitespace in dim_category",
            "rule_applied": "Trim spaces and standardize category_name and category_type to canonical Title Case.",
            "rows_affected": cat_name_or_type_fixes,
        }
    )

    # 2. Clean Account & Budget Dimensions
    acc_df = pd.read_csv(raw_dir / "raw_accounts.csv")
    for col in acc_df.columns:
        acc_df[col] = acc_df[col].astype(str).str.strip()

    bgt_df = pd.read_csv(raw_dir / "raw_budgets.csv")
    bgt_df["budget_month"] = bgt_df["budget_month"].astype(str).str.strip()
    bgt_df["month_name"] = bgt_df["month_name"].astype(str).str.strip()
    bgt_df["budget_limit"] = pd.to_numeric(bgt_df["budget_limit"], errors="coerce").round(2)

    # 3. Clean Transactions Fact Table (Zero Silent Drops)
    raw_tx = pd.read_csv(raw_dir / "raw_transactions.csv", dtype=str)
    df = raw_tx.copy()

    # Check currency / whitespace formatting noise in amount
    raw_amt_str = df["amount"].fillna("")
    currency_mask = raw_amt_str.str.contains(r"(?i)inr|[₹$,]|^\s+|\s+$", regex=True, na=False)
    dq_log.append(
        {
            "issue": "Currency symbols, commas, or extra spaces in amount",
            "rule_applied": "Strip INR, currency symbols, commas, and whitespace before numeric conversion.",
            "rows_affected": int(currency_mask.sum()),
        }
    )

    df["parsed_date"] = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce")
    df["parsed_amount"] = parse_amount_series(df["amount"])

    missing_amt_mask = df["parsed_amount"].isna()
    non_positive_mask = df["parsed_amount"].notna() & (df["parsed_amount"] <= 0)
    bad_date_mask = df["parsed_date"].isna()
    invalid_mask = missing_amt_mask | non_positive_mask | bad_date_mask

    quarantined = df.loc[invalid_mask].copy()
    reasons: List[str] = []
    for idx in quarantined.index:
        if missing_amt_mask.loc[idx]:
            reasons.append("Missing or non-numeric amount")
        elif non_positive_mask.loc[idx]:
            reasons.append("Non-positive or negative refund/zero amount (<= 0)")
        else:
            reasons.append("Invalid calendar transaction date")
    quarantined["quarantine_reason"] = reasons
    quarantined.drop(columns=["parsed_date", "parsed_amount"]).to_csv(
        clean_dir / "quarantined_transactions.csv", index=False
    )

    dq_log.append(
        {
            "issue": "Missing or non-numeric amount",
            "rule_applied": "Quarantine rows lacking valid numeric amount into quarantined_transactions.csv.",
            "rows_affected": int(missing_amt_mask.sum()),
        }
    )
    dq_log.append(
        {
            "issue": "Non-positive or negative malformed refund amount",
            "rule_applied": "Quarantine rows with amount <= 0 instead of silent drop to protect expense sums.",
            "rows_affected": int(non_positive_mask.sum()),
        }
    )
    dq_log.append(
        {
            "issue": "Invalid calendar date (e.g., 2026-09-31)",
            "rule_applied": "Quarantine unparseable calendar dates rather than coercing or dropping silently.",
            "rows_affected": int(bad_date_mask.sum()),
        }
    )

    valid_df = df.loc[~invalid_mask].copy()

    # Standardize transaction type and description
    raw_type_str = valid_df["type"].fillna("")
    valid_df["type"] = valid_df["type"].fillna("").str.strip().str.title()
    type_fixes = int((raw_type_str != valid_df["type"]).sum())
    dq_log.append(
        {
            "issue": "Inconsistent casing/whitespace in transaction type",
            "rule_applied": "Trim whitespace and normalize type labels to Income or Expense.",
            "rows_affected": type_fixes,
        }
    )
    valid_df["description"] = valid_df["description"].fillna("").str.strip()
    valid_df["payment_channel"] = valid_df["payment_channel"].fillna("UPI Wallet").str.strip()
    valid_df["is_recurring"] = valid_df["is_recurring"].fillna("No").str.strip().str.title()

    # Normalize & impute categories
    norm_cats: List[str] = []
    imputed_count = 0
    casing_cat_fixes = 0
    for raw_c, desc, t_type in zip(valid_df["category"], valid_df["description"], valid_df["type"]):
        norm_c, was_imputed = normalize_category(raw_c, desc, t_type)
        norm_cats.append(norm_c)
        if was_imputed:
            imputed_count += 1
        elif str(raw_c) != norm_c:
            casing_cat_fixes += 1
    valid_df["category"] = norm_cats

    dq_log.append(
        {
            "issue": "Blank or uncategorised expense/refund category",
            "rule_applied": "Impute missing categories deterministically using description keyword matching.",
            "rows_affected": imputed_count,
        }
    )
    dq_log.append(
        {
            "issue": "Inconsistent spacing/casing in transaction category",
            "rule_applied": "Trim padding and map category labels to canonical dim_category values.",
            "rows_affected": casing_cat_fixes,
        }
    )

    # Assign missing transaction_id
    tx_ids = valid_df["transaction_id"].fillna("").str.strip()
    missing_id_mask = tx_ids.eq("") | tx_ids.str.lower().isin({"nan", "none", "null"})
    auto_seq = 1
    fixed_ids: List[str] = []
    existing_ids = set(tx_ids[~missing_id_mask].tolist())
    for is_missing, existing_val in zip(missing_id_mask, tx_ids):
        if is_missing:
            candidate = f"TX-AUTO-{auto_seq:04d}"
            while candidate in existing_ids:
                auto_seq += 1
                candidate = f"TX-AUTO-{auto_seq:04d}"
            existing_ids.add(candidate)
            fixed_ids.append(candidate)
            auto_seq += 1
        else:
            fixed_ids.append(existing_val)
    valid_df["transaction_id"] = fixed_ids
    dq_log.append(
        {
            "issue": "Missing transaction_id on valid transaction",
            "rule_applied": "Generate sequential TX-AUTO-0001 style primary key for valid rows lacking an ID.",
            "rows_affected": int(missing_id_mask.sum()),
        }
    )

    # Deduplicate by transaction_id
    before_dedup = len(valid_df)
    valid_df = valid_df.drop_duplicates(subset=["transaction_id"], keep="first").copy()
    dup_removed = before_dedup - len(valid_df)
    dq_log.append(
        {
            "issue": "Duplicate transaction_id records",
            "rule_applied": "Retain first chronological occurrence per transaction_id and remove exact duplicates.",
            "rows_affected": dup_removed,
        }
    )

    # Map foreign keys to Star-Schema dimensions
    dim_date = build_dim_date("2026-07-01", "2026-12-31")
    cat_map = dict(zip(cat_df["category_name"], cat_df["category_id"]))
    acc_map = dict(zip(acc_df["payment_channel"], acc_df["account_id"]))

    valid_df["date"] = valid_df["parsed_date"].dt.strftime("%Y-%m-%d")
    valid_df["date_key"] = valid_df["parsed_date"].dt.strftime("%Y%m%d").astype(int)
    valid_df["year_month"] = valid_df["parsed_date"].dt.strftime("%Y-%m")
    valid_df["month_name"] = valid_df["parsed_date"].dt.strftime("%b %Y")
    valid_df["category_id"] = valid_df["category"].map(cat_map)
    valid_df["account_id"] = valid_df["payment_channel"].map(acc_map)
    valid_df["amount"] = valid_df["parsed_amount"].round(2)

    fact_cols = [
        "transaction_id",
        "date_key",
        "date",
        "year_month",
        "month_name",
        "type",
        "category_id",
        "category",
        "account_id",
        "payment_channel",
        "description",
        "amount",
        "is_recurring",
    ]
    fact_df = valid_df[fact_cols].sort_values(["date", "transaction_id"]).reset_index(drop=True)

    # Save cleaned Star-Schema CSVs & logs
    dim_date.to_csv(clean_dir / "dim_date.csv", index=False)
    cat_df.to_csv(clean_dir / "dim_category.csv", index=False)
    acc_df.to_csv(clean_dir / "dim_account.csv", index=False)
    bgt_df.to_csv(clean_dir / "dim_budget.csv", index=False)
    fact_df.to_csv(clean_dir / "fact_transactions.csv", index=False)

    dq_df = pd.DataFrame(dq_log)
    dq_df.to_csv(clean_dir / "data_quality_log.csv", index=False)
    dq_df.to_csv(reports_dir / "data_quality_log.csv", index=False)

    return {
        "raw_rows": len(raw_tx),
        "cleaned_rows": len(fact_df),
        "duplicates_removed": dup_removed,
        "quarantined_rows": len(quarantined),
        "imputed_categories": imputed_count,
        "generated_ids": int(missing_id_mask.sum()),
        "dim_date_rows": len(dim_date),
    }


if __name__ == "__main__":
    stats = clean_star_schema()
    print(
        f"Cleaning complete: {stats['raw_rows']} raw -> {stats['cleaned_rows']} clean fact rows "
        f"({stats['duplicates_removed']} duplicates removed, "
        f"{stats['quarantined_rows']} quarantined, "
        f"{stats['imputed_categories']} categories imputed, "
        f"{stats['generated_ids']} auto IDs assigned)."
    )
