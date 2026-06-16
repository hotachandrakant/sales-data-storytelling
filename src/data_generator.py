"""
Synthetic E-Commerce Data Generator
====================================
Creates a realistic, multi-year e-commerce transaction dataset so the entire
analytics project is fully reproducible without any external downloads.

The generator deliberately bakes in real-world patterns that make the
downstream analysis interesting:

* Q4 holiday seasonality + a steady year-over-year growth trend
* Three customer segments with different basket sizes and loyalty
* Repeat-purchase behaviour with decaying retention (powers cohort analysis)
* A discount -> profit trade-off (heavy discounting destroys margin)
* Category / sub-category margin differences
* Geographic spread across US states (powers the choropleth map)

Run:  python src/data_generator.py
"""

from __future__ import annotations

import os
from datetime import timedelta

import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)
OUT_PATH = os.path.join("data", "ecommerce_sales.csv")

# ----------------------------------------------------------------------------
# Reference data
# ----------------------------------------------------------------------------
SEGMENTS = {
    # segment        : (share, basket_multiplier, loyalty/retention)
    "Consumer":   (0.52, 1.0, 0.82),
    "Corporate":  (0.30, 1.6, 0.88),
    "Home Office": (0.18, 1.2, 0.85),
}

# category -> sub_categories -> (base_price, base_margin)
CATALOG = {
    "Technology": {
        "Phones":      (450, 0.22),
        "Laptops":     (980, 0.18),
        "Accessories": (45, 0.35),
        "Tablets":     (520, 0.20),
    },
    "Furniture": {
        "Chairs":      (230, 0.14),
        "Tables":      (410, 0.10),
        "Bookcases":   (180, 0.12),
        "Furnishings": (60, 0.28),
    },
    "Office Supplies": {
        "Binders":     (15, 0.40),
        "Paper":       (12, 0.45),
        "Storage":     (55, 0.30),
        "Art":         (25, 0.38),
        "Appliances":  (140, 0.22),
    },
}

SHIP_MODES = ["Standard Class", "Second Class", "First Class", "Same Day"]
SHIP_MODE_P = [0.60, 0.20, 0.15, 0.05]

# (state, abbreviation, region, population weight)
STATES = [
    ("California", "CA", "West", 0.18), ("Texas", "TX", "Central", 0.12),
    ("New York", "NY", "East", 0.10), ("Florida", "FL", "South", 0.08),
    ("Illinois", "IL", "Central", 0.06), ("Pennsylvania", "PA", "East", 0.05),
    ("Ohio", "OH", "East", 0.05), ("Washington", "WA", "West", 0.05),
    ("Georgia", "GA", "South", 0.04), ("North Carolina", "NC", "South", 0.04),
    ("Michigan", "MI", "Central", 0.04), ("Arizona", "AZ", "West", 0.03),
    ("Massachusetts", "MA", "East", 0.03), ("Virginia", "VA", "South", 0.03),
    ("Colorado", "CO", "West", 0.03), ("Oregon", "OR", "West", 0.02),
    ("Tennessee", "TN", "South", 0.02), ("Missouri", "MO", "Central", 0.02),
    ("Minnesota", "MN", "Central", 0.02), ("Nevada", "NV", "West", 0.02),
]
STATE_NAMES = [s[0] for s in STATES]
STATE_W = np.array([s[3] for s in STATES])
STATE_W = STATE_W / STATE_W.sum()

START = pd.Timestamp("2021-01-01")
END = pd.Timestamp("2024-12-31")
N_CUSTOMERS = 900

FIRST_NAMES = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael",
               "Linda", "William", "Elizabeth", "David", "Barbara", "Richard", "Susan",
               "Joseph", "Jessica", "Thomas", "Sarah", "Chris", "Karen", "Daniel", "Nancy",
               "Priya", "Wei", "Ananya", "Diego", "Fatima", "Omar", "Yuki", "Sofia"]
LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller",
              "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Wilson", "Lee",
              "Patel", "Kim", "Nguyen", "Khan", "Singh", "Chen", "Adams", "Reed"]


def _seasonal_factor(date: pd.Timestamp) -> float:
    """Holiday-driven seasonality + steady year-over-year growth."""
    month = date.month
    # Strong Nov/Dec lift, mild summer dip
    month_factor = 1.0 + 0.45 * np.exp(-((month - 11.5) ** 2) / 3.0)
    if month in (6, 7):
        month_factor *= 0.9
    years_in = (date.year - START.year) + (date.month - 1) / 12.0
    growth = 1.0 + 0.16 * years_in  # ~16% annual growth
    return month_factor * growth


def _make_customers() -> pd.DataFrame:
    seg_names = list(SEGMENTS.keys())
    seg_p = np.array([SEGMENTS[s][0] for s in seg_names])
    rows = []
    for i in range(N_CUSTOMERS):
        seg = RNG.choice(seg_names, p=seg_p)
        # cohort signup month, weighted slightly toward later (acquisition growth)
        n_months = (END.to_period("M") - START.to_period("M")).n
        w = np.linspace(0.6, 1.4, n_months + 1)
        w = w / w.sum()
        offset = RNG.choice(np.arange(n_months + 1), p=w)
        signup = (START.to_period("M") + offset).to_timestamp()
        name = f"{RNG.choice(FIRST_NAMES)} {RNG.choice(LAST_NAMES)}"
        st_idx = RNG.choice(len(STATES), p=STATE_W)
        rows.append({
            "customer_id": f"CUST-{1000 + i}",
            "customer_name": name,
            "segment": seg,
            "signup_date": signup,
            "state": STATES[st_idx][0],
            "state_abbr": STATES[st_idx][1],
            "region": STATES[st_idx][2],
            "activity": RNG.uniform(0.4, 1.6),  # individual purchase propensity
        })
    return pd.DataFrame(rows)


def _pick_product():
    category = RNG.choice(list(CATALOG.keys()), p=[0.36, 0.24, 0.40])
    subs = CATALOG[category]
    sub = RNG.choice(list(subs.keys()))
    base_price, base_margin = subs[sub]
    return category, sub, base_price, base_margin


def generate() -> pd.DataFrame:
    customers = _make_customers()
    records = []
    order_counter = 1

    month_index = pd.period_range(START, END, freq="M")

    for _, cust in customers.iterrows():
        loyalty = SEGMENTS[cust["segment"]][2]
        basket_mult = SEGMENTS[cust["segment"]][1]
        active = True
        retention = loyalty
        for period in month_index:
            m_start = period.to_timestamp()
            if m_start < cust["signup_date"]:
                continue
            # is the customer active this month?
            base_p = 0.30 * cust["activity"] * retention
            base_p *= _seasonal_factor(m_start) / 1.2
            if RNG.random() > min(base_p, 0.95):
                # decay retention when not purchasing
                retention *= loyalty
                continue
            retention = min(1.0, retention * 1.02)  # active customers stay engaged

            n_orders = 1 + RNG.poisson(0.4)
            for _o in range(n_orders):
                order_id = f"ORD-{period.year}-{order_counter:06d}"
                order_counter += 1
                day = RNG.integers(1, period.days_in_month + 1)
                order_date = pd.Timestamp(period.year, period.month, int(day))
                ship_delay = int(RNG.choice([1, 2, 3, 4, 5, 6, 7],
                                            p=[.1, .2, .25, .2, .12, .08, .05]))
                ship_date = order_date + timedelta(days=ship_delay)
                ship_mode = RNG.choice(SHIP_MODES, p=SHIP_MODE_P)

                n_items = 1 + RNG.poisson(0.8)
                for _i in range(n_items):
                    category, sub, base_price, base_margin = _pick_product()
                    qty = int(1 + RNG.poisson(1.2 * basket_mult))
                    qty = max(1, qty)
                    unit_price = base_price * RNG.uniform(0.85, 1.25)

                    # discount behaviour: corporate gets more, some sub_cats deep
                    disc_choices = [0, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5]
                    disc_p = [.34, .22, .15, .12, .09, .05, .03]
                    discount = float(RNG.choice(disc_choices, p=disc_p))
                    if cust["segment"] == "Corporate":
                        discount = min(0.6, discount + 0.05)

                    sales = unit_price * qty * (1 - discount)
                    # profit: margin shrinks fast as discount rises (can go negative)
                    eff_margin = base_margin - discount * 1.15
                    profit = sales * eff_margin
                    profit *= RNG.uniform(0.9, 1.1)

                    records.append({
                        "order_id": order_id,
                        "order_date": order_date,
                        "ship_date": ship_date,
                        "ship_mode": ship_mode,
                        "customer_id": cust["customer_id"],
                        "customer_name": cust["customer_name"],
                        "segment": cust["segment"],
                        "region": cust["region"],
                        "state": cust["state"],
                        "state_abbr": cust["state_abbr"],
                        "category": category,
                        "sub_category": sub,
                        "quantity": qty,
                        "discount": round(discount, 2),
                        "sales": round(sales, 2),
                        "profit": round(profit, 2),
                    })

    df = pd.DataFrame.from_records(records)
    df = df.sort_values("order_date").reset_index(drop=True)
    return df


def main():
    os.makedirs("data", exist_ok=True)
    df = generate()
    df.to_csv(OUT_PATH, index=False)
    print(f"Generated {len(df):,} line items / "
          f"{df['order_id'].nunique():,} orders / "
          f"{df['customer_id'].nunique():,} customers")
    print(f"Date range: {df['order_date'].min().date()} -> {df['order_date'].max().date()}")
    print(f"Total sales: ${df['sales'].sum():,.0f} | "
          f"Total profit: ${df['profit'].sum():,.0f}")
    print(f"Saved to {OUT_PATH}")


if __name__ == "__main__":
    main()
