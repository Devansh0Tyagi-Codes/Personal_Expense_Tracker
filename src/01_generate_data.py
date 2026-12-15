"""P4: Seeded synthetic raw Star-Schema dataset generator.

Generates four raw CSV tables in `data/raw/` using a fixed seed (SEED = 2026)
for the Personal Expense Tracker and Budget Dashboard (Jul 2026 - Dec 2026),
injecting realistic data-quality defects (duplicates, missing transaction ID,
uncategorised expense and refund rows, currency formatting noise, inconsistent
text casing/whitespace, negative malformed refund, zero/NA amounts, and an
invalid calendar date) for downstream audited cleaning in `src/02_clean_data.py`.
"""

from __future__ import annotations

import random
from pathlib import Path
from typing import List, Tuple

import pandas as pd

SEED = 2026
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"

CANONICAL_ACCOUNTS: List[Tuple[str, str, str, str]] = [
    ("ACC-BANK", "HDFC Savings (NEFT/IMPS)", "Bank Transfer", "Active"),
    ("ACC-UPI", "PhonePe / GPay UPI", "UPI Wallet", "Active"),
    ("ACC-CC", "ICICI Coral Credit Card", "Credit Card", "Active"),
    ("ACC-DC", "SBI RuPay Debit Card", "Debit Card", "Active"),
]

# Intentional whitespace/casing defects in raw_categories.csv for P6 testing
RAW_CATEGORIES: List[Tuple[str, str, str, str]] = [
    ("CAT-01", "Salary", "Income", "Primary Inflow"),
    ("CAT-02", "Freelance", "Income", "Secondary Inflow"),
    ("CAT-03", "Investment", "Income", "Passive Inflow"),
    ("CAT-04", "Other Income", "Income", "Refund & Cashback"),
    ("CAT-05", "Housing & Rent", "Expense", "Fixed"),
    ("CAT-06", "Utilities & Bills", "Expense", "Fixed"),
    ("CAT-07", "  food & dining ", "expense", "Essential Variable"),
    ("CAT-08", "Transportation", "Expense", "Essential Variable"),
    ("CAT-09", "Education", "Expense", "Growth & Learning"),
    ("CAT-10", "shopping  ", "Expense", "Discretionary"),
    ("CAT-11", "Healthcare", "Expense", "Essential Variable"),
    ("CAT-12", "Entertainment", "Expense", "Discretionary"),
]

RAW_BUDGETS: List[Tuple[int, str, str, float]] = [
    (1, "2026-07", "Jul 2026", 38000.00),
    (2, "2026-08", "Aug 2026", 38000.00),
    (3, "2026-09", "Sep 2026", 38000.00),
    (4, "2026-10", "Oct 2026", 38000.00),
    (5, "2026-11", "Nov 2026", 38000.00),
    (6, "2026-12", "Dec 2026", 38000.00),
]

# 67 canonical transactions across Jul 2026 - Dec 2026 (INR)
# Columns: transaction_id, date, type, category, description, amount, payment_channel, is_recurring
CANONICAL_TRANSACTIONS: List[Tuple[str, str, str, str, str, float, str, str]] = [
    # July 2026 (Expenses = 35,800 -> NEAR LIMIT | Income = 56,500)
    ("TX-2001", "2026-07-01", "Income", "Salary", "Monthly Salary Credit", 50000.0, "Bank Transfer", "Yes"),
    ("TX-2002", "2026-07-02", "Expense", "Housing & Rent", "Apartment Monthly Rent", 13500.0, "Bank Transfer", "Yes"),
    ("TX-2003", "2026-07-05", "Expense", "Utilities & Bills", "Electricity, Water & Fiber Internet", 3450.0, "UPI Wallet", "Yes"),
    ("TX-2004", "2026-07-09", "Expense", "Food & Dining", "Monthly Groceries & Fresh Produce", 6100.0, "UPI Wallet", "No"),
    ("TX-2005", "2026-07-12", "Expense", "Transportation", "Metro Card Top-up & Petrol", 2350.0, "Debit Card", "No"),
    ("TX-2006", "2026-07-14", "Income", "Freelance", "Python Web Scraping Deliverable", 6500.0, "Bank Transfer", "No"),
    ("TX-2007", "2026-07-17", "Expense", "Education", "SQL & Data Modeling Textbooks", 2900.0, "Credit Card", "No"),
    ("TX-2008", "2026-07-21", "Expense", "Shopping", "Formal Shirt & Office Supplies", 3600.0, "Credit Card", "No"),
    ("TX-2009", "2026-07-25", "Expense", "Healthcare", "Dental Consultation & Pharmacy", 1150.0, "UPI Wallet", "No"),
    ("TX-2010", "2026-07-29", "Expense", "Entertainment", "IMAX Movie & Streaming Renewal", 1850.0, "UPI Wallet", "Yes"),
    ("TX-2011", "2026-07-31", "Expense", "Food & Dining", "Month-End Cafe & Bakery Snacks", 900.0, "UPI Wallet", "No"),
    # August 2026 (Expenses = 42,700 -> EXCEEDED | Income = 52,800)
    ("TX-2012", "2026-08-01", "Income", "Salary", "Monthly Salary Credit", 50000.0, "Bank Transfer", "Yes"),
    ("TX-2013", "2026-08-02", "Expense", "Housing & Rent", "Apartment Monthly Rent", 13500.0, "Bank Transfer", "Yes"),
    ("TX-2014", "2026-08-05", "Expense", "Utilities & Bills", "Electricity, Gas & Mobile Postpaid", 3600.0, "UPI Wallet", "Yes"),
    ("TX-2015", "2026-08-08", "Expense", "Food & Dining", "Supermarket & Family Dinner", 6800.0, "Credit Card", "No"),
    ("TX-2016", "2026-08-11", "Expense", "Transportation", "Intercity Bus & Cab Commute", 2700.0, "UPI Wallet", "No"),
    ("TX-2017", "2026-08-15", "Income", "Investment", "Mutual Fund Quarterly Dividend", 2800.0, "Bank Transfer", "No"),
    ("TX-2018", "2026-08-16", "Expense", "Education", "Data Analytics Certification Exam", 4200.0, "Credit Card", "No"),
    ("TX-2019", "2026-08-18", "Expense", "Healthcare", "Apollo Pharmacy Medicines & First Aid", 1400.0, "UPI Wallet", "No"),
    ("TX-2020", "2026-08-22", "Expense", "Shopping", "Bluetooth Earbuds & Monsoon Backpack", 6450.0, "Credit Card", "No"),
    ("TX-2021", "2026-08-27", "Expense", "Entertainment", "Live Comedy Show & Bowling", 2400.0, "UPI Wallet", "No"),
    ("TX-2022", "2026-08-31", "Expense", "Shopping", "Month-End Desk Lamp & Cables", 1650.0, "Debit Card", "No"),
    # September 2026 (Expenses = 29,800 -> WITHIN BUDGET | Income = 55,200)
    ("TX-2023", "2026-09-01", "Income", "Salary", "Monthly Salary Credit (Revised)", 52000.0, "Bank Transfer", "Yes"),
    ("TX-2024", "2026-09-01", "Expense", "Transportation", "Boundary Day-1 Metro Monthly Pass", 850.0, "UPI Wallet", "Yes"),
    ("TX-2025", "2026-09-02", "Expense", "Housing & Rent", "Apartment Monthly Rent", 13500.0, "Bank Transfer", "Yes"),
    ("TX-2026", "2026-09-05", "Expense", "Utilities & Bills", "Electricity, Water & Fiber Plan", 2950.0, "UPI Wallet", "Yes"),
    ("TX-2027", "2026-09-09", "Expense", "Food & Dining", "Weekly Meal Prep & Groceries", 4550.0, "UPI Wallet", "No"),
    ("TX-2028", "2026-09-12", "Expense", "Transportation", "Two-Wheeler Servicing & Fuel", 1750.0, "Debit Card", "No"),
    ("TX-2029", "2026-09-17", "Expense", "Education", "DBMS & SQL Practice Course", 1750.0, "Credit Card", "No"),
    ("TX-2030", "2026-09-21", "Expense", "Shopping", "Kitchen Storage & Tiffin Box", 2350.0, "Debit Card", "No"),
    ("TX-2031", "2026-09-25", "Expense", "Healthcare", "General Clinic & Blood Panel", 850.0, "UPI Wallet", "No"),
    ("TX-2032", "2026-09-28", "Expense", "Entertainment", "Weekend Book Fair & Cinema", 1250.0, "UPI Wallet", "No"),
    ("TX-2033", "2026-09-30", "Income", "Other Income", "Amazon Order Cashback & Refund Credit", 3200.0, "Bank Transfer", "No"),
    # October 2026 (Expenses = 41,700 -> EXCEEDED | Income = 61,200)
    ("TX-2034", "2026-10-01", "Income", "Salary", "Monthly Salary Credit", 52000.0, "Bank Transfer", "Yes"),
    ("TX-2035", "2026-10-02", "Expense", "Housing & Rent", "Apartment Monthly Rent", 13500.0, "Bank Transfer", "Yes"),
    ("TX-2036", "2026-10-05", "Expense", "Utilities & Bills", "Electricity, Gas & Mobile Plan", 3400.0, "UPI Wallet", "Yes"),
    ("TX-2037", "2026-10-09", "Expense", "Food & Dining", "Festive Sweets & Family Dining", 6950.0, "Credit Card", "No"),
    ("TX-2038", "2026-10-12", "Expense", "Transportation", "Diwali Hometown Train & Cab", 3100.0, "Debit Card", "No"),
    ("TX-2039", "2026-10-15", "Income", "Freelance", "Power BI KPI Audit Consulting", 9200.0, "Bank Transfer", "No"),
    ("TX-2040", "2026-10-17", "Expense", "Education", "Cloud Analytics Workshop Fee", 2200.0, "Credit Card", "No"),
    ("TX-2041", "2026-10-22", "Expense", "Shopping", "Festive Ethnic Wear & Gifts", 7400.0, "Credit Card", "No"),
    ("TX-2042", "2026-10-25", "Expense", "Healthcare", "Eye Checkup & Lens Solution", 1300.0, "UPI Wallet", "No"),
    ("TX-2043", "2026-10-29", "Expense", "Entertainment", "Festive Fair & Dinner Outing", 2750.0, "UPI Wallet", "No"),
    ("TX-2044", "2026-10-31", "Expense", "Shopping", "Month-End Flash Sale Powerbank", 1100.0, "Credit Card", "No"),
    # November 2026 (Expenses = 34,650 -> NEAR LIMIT | Income = 53,800)
    ("TX-2045", "2026-11-01", "Income", "Salary", "Monthly Salary Credit", 52000.0, "Bank Transfer", "Yes"),
    ("TX-2046", "2026-11-02", "Expense", "Housing & Rent", "Apartment Monthly Rent", 13500.0, "Bank Transfer", "Yes"),
    ("TX-2047", "2026-11-05", "Expense", "Utilities & Bills", "Monthly Broadband & Electricity Bill", 3350.0, "UPI Wallet", "Yes"),
    ("TX-2048", "2026-11-09", "Expense", "Food & Dining", "Monthly Groceries & Mess Plan", 5800.0, "UPI Wallet", "No"),
    ("TX-2049", "2026-11-12", "Expense", "Transportation", "Metro Card & Fuel Refill", 2300.0, "Debit Card", "No"),
    ("TX-2050", "2026-11-16", "Expense", "Education", "Oracle SQL Reference Guide", 2400.0, "Credit Card", "No"),
    ("TX-2051", "2026-11-18", "Income", "Other Income", "Credit Card Reward Cashback", 1800.0, "Bank Transfer", "No"),
    ("TX-2052", "2026-11-20", "Expense", "Shopping", "Casual Sneakers & Hoodie", 3450.0, "Credit Card", "No"),
    ("TX-2053", "2026-11-24", "Expense", "Healthcare", "Seasonal Flu Pharmacy Visit", 1100.0, "UPI Wallet", "No"),
    ("TX-2054", "2026-11-27", "Expense", "Entertainment", "Streaming Bundle & Gaming", 1700.0, "UPI Wallet", "Yes"),
    ("TX-2055", "2026-11-30", "Expense", "Food & Dining", "Month-End Group Study Pizza", 1050.0, "UPI Wallet", "No"),
    # December 2026 (Expenses = 43,700 -> EXCEEDED | Income = 64,900)
    ("TX-2056", "2026-12-01", "Income", "Salary", "Monthly Salary Credit", 52000.0, "Bank Transfer", "Yes"),
    ("TX-2057", "2026-12-02", "Expense", "Housing & Rent", "Apartment Monthly Rent", 13500.0, "Bank Transfer", "Yes"),
    ("TX-2058", "2026-12-05", "Expense", "Utilities & Bills", "Winter Geyser Electricity & Fiber", 3750.0, "UPI Wallet", "Yes"),
    ("TX-2059", "2026-12-09", "Expense", "Food & Dining", "Groceries & Year-End Dinners", 6600.0, "Credit Card", "No"),
    ("TX-2060", "2026-12-12", "Expense", "Transportation", "Year-End Train & Airport Cab", 4100.0, "Debit Card", "No"),
    ("TX-2061", "2026-12-14", "Income", "Freelance", "Python ETL Automation Script", 10500.0, "Bank Transfer", "No"),
    ("TX-2062", "2026-12-16", "Expense", "Education", "Capstone Project Hosting & Cloud", 2800.0, "Credit Card", "No"),
    ("TX-2063", "2026-12-20", "Expense", "Shopping", "Winter Jacket & Laptop Sleeve", 6900.0, "Credit Card", "No"),
    ("TX-2064", "2026-12-21", "Income", "Investment", "Equity Dividend Payout", 2400.0, "Bank Transfer", "No"),
    ("TX-2065", "2026-12-24", "Expense", "Healthcare", "Physiotherapy & Health Check", 1600.0, "UPI Wallet", "No"),
    ("TX-2066", "2026-12-28", "Expense", "Entertainment", "Concert Tickets & Museum Pass", 2950.0, "UPI Wallet", "No"),
    ("TX-2067", "2026-12-31", "Expense", "Entertainment", "New Year Eve Outing", 1500.0, "UPI Wallet", "No"),
]


def build_raw_datasets(raw_dir: Path = RAW_DIR, seed: int = SEED) -> dict:
    """Write reproducible raw CSV tables with injected data-quality anomalies."""
    rng = random.Random(seed)
    raw_dir.mkdir(parents=True, exist_ok=True)

    # 1. Raw dimensions
    pd.DataFrame(
        CANONICAL_ACCOUNTS,
        columns=["account_id", "account_name", "payment_channel", "status"],
    ).to_csv(raw_dir / "raw_accounts.csv", index=False)

    pd.DataFrame(
        RAW_CATEGORIES,
        columns=["category_id", "category_name", "category_type", "spend_nature"],
    ).to_csv(raw_dir / "raw_categories.csv", index=False)

    pd.DataFrame(
        RAW_BUDGETS,
        columns=["budget_id", "budget_month", "month_name", "budget_limit"],
    ).to_csv(raw_dir / "raw_budgets.csv", index=False)

    # 2. Raw transactions with deterministic planted defects (67 canonical -> 73 raw rows)
    rows = []
    for tx in CANONICAL_TRANSACTIONS:
        tx_id, dt, tx_type, cat, desc, amt, channel, rec = tx
        amt_val: object = int(amt) if float(amt).is_integer() else amt

        # Plant currency formatting & whitespace/casing defects on specific rows
        if tx_id == "TX-2004":
            tx_type = "  expense "
            cat = "  food & dining "
            amt_val = "₹6,100"
        elif tx_id == "TX-2013":
            amt_val = "INR 13,500"
        elif tx_id == "TX-2019":
            tx_id = ""  # Missing ID -> auto-assigned TX-AUTO-0001
            cat = ""    # Uncategorised expense -> imputed Healthcare via "Pharmacy"
        elif tx_id == "TX-2033":
            cat = ""    # Uncategorised refund credit -> imputed Other Income via "Refund"
        elif tx_id == "TX-2041":
            cat = "shopping  "
            amt_val = " 7,400.00 "
        elif tx_id == "TX-2047":
            cat = ""    # Uncategorised expense -> imputed Utilities & Bills via "Broadband"
            tx_type = "EXPENSE"

        rows.append(
            {
                "transaction_id": tx_id,
                "date": dt,
                "type": tx_type,
                "category": cat,
                "description": desc,
                "amount": amt_val,
                "payment_channel": channel,
                "is_recurring": rec,
            }
        )

    # Inject 2 exact duplicate rows (TX-2005 and TX-2037)
    rows.append(
        {
            "transaction_id": "TX-2005",
            "date": "2026-07-12",
            "type": "Expense",
            "category": "Transportation",
            "description": "Metro Card Top-up & Petrol",
            "amount": 2350,
            "payment_channel": "Debit Card",
            "is_recurring": "No",
        }
    )
    rows.append(
        {
            "transaction_id": "TX-2037",
            "date": "2026-10-09",
            "type": "Expense",
            "category": "Food & Dining",
            "description": "Festive Sweets & Family Dining",
            "amount": 6950,
            "payment_channel": "Credit Card",
            "is_recurring": "No",
        }
    )

    # Inject 4 invalid rows for zero-silent-drop quarantine testing
    rows.extend(
        [
            {
                "transaction_id": "TX-9901",
                "date": "2026-08-24",
                "type": "Expense",
                "category": "Shopping",
                "description": "Malformed Negative Refund Reversal",
                "amount": -850,
                "payment_channel": "Credit Card",
                "is_recurring": "No",
            },
            {
                "transaction_id": "TX-9902",
                "date": "2026-10-18",
                "type": "Expense",
                "category": "Food & Dining",
                "description": "Zero Amount Placeholder Entry",
                "amount": 0,
                "payment_channel": "UPI Wallet",
                "is_recurring": "No",
            },
            {
                "transaction_id": "TX-9903",
                "date": "2026-11-15",
                "type": "Expense",
                "category": "Healthcare",
                "description": "Missing Numeric Amount Receipt",
                "amount": "N/A",
                "payment_channel": "UPI Wallet",
                "is_recurring": "No",
            },
            {
                "transaction_id": "TX-9904",
                "date": "2026-09-31",
                "type": "Expense",
                "category": "Utilities & Bills",
                "description": "Invalid Calendar Date Test Entry",
                "amount": 1200,
                "payment_channel": "UPI Wallet",
                "is_recurring": "No",
            },
        ]
    )

    # Deterministically shuffle duplicate/corrupted tail rows slightly with seeded RNG
    tail = rows[67:]
    rng.shuffle(tail)
    raw_df = pd.DataFrame(rows[:67] + tail)
    raw_df.to_csv(raw_dir / "raw_transactions.csv", index=False)

    return {
        "seed": seed,
        "raw_transactions_rows": len(raw_df),
        "raw_categories_rows": len(RAW_CATEGORIES),
        "raw_accounts_rows": len(CANONICAL_ACCOUNTS),
        "raw_budgets_rows": len(RAW_BUDGETS),
        "raw_dir": str(raw_dir),
    }


if __name__ == "__main__":
    summary = build_raw_datasets()
    print(
        f"Generated raw CSVs (SEED={summary['seed']}) in {summary['raw_dir']}: "
        f"{summary['raw_transactions_rows']} raw transactions, "
        f"{summary['raw_categories_rows']} categories, "
        f"{summary['raw_accounts_rows']} accounts, "
        f"{summary['raw_budgets_rows']} budgets."
    )
