"""
Static visualisation suite (Matplotlib + Seaborn)
=================================================
Loads the dataset and produces a set of publication-quality PNG charts in
outputs/charts/, plus a machine-written insights summary (outputs/insights.md).

Each chart is designed to answer one business question and reveal one insight.

Run:  python src/static_charts.py
"""

from __future__ import annotations

import os
import textwrap

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.patches import FancyBboxPatch

import viz_style as vs

DATA_PATH = os.path.join("data", "ecommerce_sales.csv")
CHART_DIR = os.path.join("outputs", "charts")
INSIGHTS = []  # collected (title, text) tuples


def load() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["order_date", "ship_date"])
    df["order_month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
    df["year"] = df["order_date"].dt.year
    df["month"] = df["order_date"].dt.month
    df["margin"] = np.where(df["sales"] != 0, df["profit"] / df["sales"], 0)
    df["ship_days"] = (df["ship_date"] - df["order_date"]).dt.days
    return df


def note(title: str, text: str) -> None:
    INSIGHTS.append((title, text))
    print(f"  • {title}: {text}")


def save(fig, name: str) -> None:
    """Save each chart as PNG (for local viewing) and SVG (renders on GitHub)."""
    png_path = os.path.join(CHART_DIR, name)
    svg_path = os.path.join(CHART_DIR, os.path.splitext(name)[0] + ".svg")
    fig.savefig(png_path)
    fig.savefig(svg_path)
    plt.close(fig)
    print(f"  saved {png_path} (+ svg)")


# ---------------------------------------------------------------------------
# 1. Executive KPI scorecard
# ---------------------------------------------------------------------------
def chart_kpis(df: pd.DataFrame) -> None:
    orders = df["order_id"].nunique()
    customers = df["customer_id"].nunique()
    sales = df["sales"].sum()
    profit = df["profit"].sum()
    margin = profit / sales
    aov = sales / orders

    monthly = df.groupby("order_month")["sales"].sum()
    # YoY growth (last full year vs previous)
    yearly = df.groupby("year")["sales"].sum()
    yoy = (yearly.iloc[-1] / yearly.iloc[-2] - 1) if len(yearly) >= 2 else np.nan

    cards = [
        ("Total Revenue", vs.money(sales), vs.PRIMARY),
        ("Total Profit", vs.money(profit), vs.ACCENT if profit > 0 else vs.WARN),
        ("Profit Margin", f"{margin*100:.1f}%", vs.GOLD),
        ("Orders", f"{orders:,}", vs.PURPLE),
        ("Customers", f"{customers:,}", vs.PRIMARY),
        ("Avg Order Value", vs.money(aov), vs.ACCENT),
    ]

    fig = plt.figure(figsize=(13, 6.2))
    vs.title_block(fig, "Executive Scorecard",
                   "Four-year performance at a glance  ·  2021–2024")

    # KPI cards
    for i, (label, value, color) in enumerate(cards):
        x = 0.04 + (i % 3) * 0.32
        y = 0.62 - (i // 3) * 0.26
        ax = fig.add_axes([x, y, 0.28, 0.20])
        ax.axis("off")
        box = FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0.02,rounding_size=0.06",
                             linewidth=0, facecolor=vs.PANEL,
                             transform=ax.transAxes)
        ax.add_patch(box)
        ax.add_patch(FancyBboxPatch((0, 0), 0.035, 1,
                                    boxstyle="round,pad=0,rounding_size=0.0",
                                    linewidth=0, facecolor=color,
                                    transform=ax.transAxes))
        ax.text(0.10, 0.62, value, fontsize=26, fontweight="bold",
                color=vs.INK, transform=ax.transAxes, va="center")
        ax.text(0.10, 0.24, label.upper(), fontsize=11, color=vs.SLATE,
                transform=ax.transAxes, va="center")

    # sparkline of monthly revenue
    ax_spark = fig.add_axes([0.04, 0.07, 0.92, 0.16])
    ax_spark.plot(monthly.index, monthly.values, color=vs.PRIMARY, lw=2)
    ax_spark.fill_between(monthly.index, monthly.values, color=vs.PRIMARY, alpha=0.10)
    ax_spark.set_title("Monthly revenue trend", loc="left", fontsize=11,
                       color=vs.SLATE, fontweight="bold")
    ax_spark.yaxis.set_major_formatter(mticker.FuncFormatter(vs.money))
    ax_spark.margins(x=0.01)
    yoy_txt = f"YoY revenue growth: {yoy*100:+.1f}%"
    fig.text(0.96, 0.985, yoy_txt, ha="right", va="top", fontsize=12,
             fontweight="bold", color=vs.ACCENT if yoy > 0 else vs.WARN)

    vs.footnote(fig)
    save(fig, "00_executive_scorecard.png")
    note("Scale", f"{vs.money(sales)} revenue and {vs.money(profit)} profit "
                  f"across {orders:,} orders, with {yoy*100:+.0f}% YoY growth.")


# ---------------------------------------------------------------------------
# 2. Revenue & profit trend with moving average
# ---------------------------------------------------------------------------
def chart_trend(df: pd.DataFrame) -> None:
    m = df.groupby("order_month").agg(sales=("sales", "sum"),
                                      profit=("profit", "sum")).reset_index()
    m["sales_ma"] = m["sales"].rolling(3, min_periods=1).mean()

    fig, ax = plt.subplots(figsize=(13, 6.4))
    fig.subplots_adjust(top=0.80, bottom=0.12)
    vs.title_block(fig, "Revenue is Growing — but Profit Lags",
                   "Monthly revenue vs profit with a 3-month moving average")

    ax.bar(m["order_month"], m["sales"], width=20, color=vs.PRIMARY, alpha=0.30,
           label="Monthly revenue")
    ax.plot(m["order_month"], m["sales_ma"], color=vs.PRIMARY, lw=2.6,
            label="Revenue (3-mo avg)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(vs.money))
    ax.set_ylabel("Revenue")

    ax2 = ax.twinx()
    ax2.plot(m["order_month"], m["profit"], color=vs.ACCENT, lw=2.2,
             label="Monthly profit")
    ax2.axhline(0, color=vs.WARN, lw=1, ls="--", alpha=0.6)
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(vs.money))
    ax2.set_ylabel("Profit", color=vs.ACCENT)
    ax2.grid(False)

    lines = ax.get_legend_handles_labels()[0] + ax2.get_legend_handles_labels()[0]
    labels = ax.get_legend_handles_labels()[1] + ax2.get_legend_handles_labels()[1]
    ax.legend(lines, labels, loc="upper left", ncol=3)

    vs.footnote(fig)
    save(fig, "01_revenue_profit_trend.png")

    peak = m.loc[m["sales"].idxmax()]
    note("Seasonality", f"Revenue peaks every Q4, topping out at "
                        f"{vs.money(peak['sales'])} in {peak['order_month'].strftime('%b %Y')}.")


# ---------------------------------------------------------------------------
# 3. Seasonality heatmap (year x month)
# ---------------------------------------------------------------------------
def chart_seasonality(df: pd.DataFrame) -> None:
    piv = df.pivot_table(index="year", columns="month", values="sales",
                         aggfunc="sum", fill_value=0) / 1000
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    fig, ax = plt.subplots(figsize=(13, 5.4))
    fig.subplots_adjust(top=0.78, bottom=0.12)
    vs.title_block(fig, "Seasonality Signature",
                   "Monthly revenue ($K) by year — the holiday quarter lights up")
    sns.heatmap(piv, ax=ax, cmap="mako_r", annot=True, fmt=".0f",
                annot_kws={"size": 9}, linewidths=1.2, linecolor="white",
                cbar_kws={"label": "Revenue ($K)"})
    ax.set_xticklabels(months, rotation=0)
    ax.set_xlabel("")
    ax.set_ylabel("")
    vs.footnote(fig)
    save(fig, "02_seasonality_heatmap.png")

    by_month = df.groupby("month")["sales"].sum()
    top_m = months[int(by_month.idxmax()) - 1]
    lift = by_month.max() / by_month.mean() - 1
    note("Peak month", f"{top_m} is the strongest month, running {lift*100:.0f}% "
                       f"above the average month — plan inventory accordingly.")


# ---------------------------------------------------------------------------
# 4. Category & sub-category breakdown (revenue + profit)
# ---------------------------------------------------------------------------
def chart_categories(df: pd.DataFrame) -> None:
    sub = (df.groupby(["category", "sub_category"])
             .agg(sales=("sales", "sum"), profit=("profit", "sum"))
             .reset_index()
             .sort_values("sales", ascending=True))

    fig, (axL, axR) = plt.subplots(1, 2, figsize=(13.5, 7))
    fig.subplots_adjust(top=0.80, bottom=0.10, wspace=0.45)
    vs.title_block(fig, "Where Money Comes From — and Where It Leaks",
                   "Revenue (left) vs profit (right) by sub-category. Red bars lose money.")

    colors = [vs.CATEGORY_COLORS[c] for c in sub["category"]]
    axL.barh(sub["sub_category"], sub["sales"], color=colors)
    axL.xaxis.set_major_formatter(mticker.FuncFormatter(vs.money))
    axL.set_title("Revenue", loc="left")

    pcolors = [vs.ACCENT if p >= 0 else vs.WARN for p in sub["profit"]]
    axR.barh(sub["sub_category"], sub["profit"], color=pcolors)
    axR.axvline(0, color=vs.SLATE, lw=1)
    axR.xaxis.set_major_formatter(mticker.FuncFormatter(vs.money))
    axR.set_title("Profit", loc="left")

    # legend for categories
    handles = [plt.Rectangle((0, 0), 1, 1, color=v) for v in vs.CATEGORY_COLORS.values()]
    axL.legend(handles, vs.CATEGORY_COLORS.keys(), loc="lower right")

    vs.footnote(fig)
    save(fig, "03_category_breakdown.png")

    losers = sub[sub["profit"] < 0]["sub_category"].tolist()
    if losers:
        note("Margin leak", f"{', '.join(losers)} generate revenue but post negative "
                            f"profit — prime candidates for repricing or discount caps.")


# ---------------------------------------------------------------------------
# 5. Pareto analysis (80/20 rule)
# ---------------------------------------------------------------------------
def chart_pareto(df: pd.DataFrame) -> None:
    s = (df.groupby("sub_category")["sales"].sum()
           .sort_values(ascending=False))
    cum = s.cumsum() / s.sum() * 100

    fig, ax = plt.subplots(figsize=(13, 6.2))
    fig.subplots_adjust(top=0.80, bottom=0.18)
    vs.title_block(fig, "The Pareto Principle in Action",
                   "A handful of sub-categories drive the majority of revenue")
    ax.bar(range(len(s)), s.values, color=vs.PRIMARY, alpha=0.85)
    ax.set_xticks(range(len(s)))
    ax.set_xticklabels(s.index, rotation=40, ha="right")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(vs.money))
    ax.set_ylabel("Revenue")

    ax2 = ax.twinx()
    ax2.plot(range(len(s)), cum.values, color=vs.WARN, marker="o", lw=2)
    ax2.axhline(80, color=vs.SLATE, ls="--", lw=1)
    ax2.text(len(s) - 1, 82, "80% line", ha="right", color=vs.SLATE, fontsize=9)
    ax2.set_ylim(0, 105)
    ax2.yaxis.set_major_formatter(mticker.PercentFormatter())
    ax2.set_ylabel("Cumulative %")
    ax2.grid(False)

    n80 = int((cum <= 80).sum()) + 1
    vs.footnote(fig)
    save(fig, "04_pareto_analysis.png")
    note("Concentration", f"The top {n80} of {len(s)} sub-categories account for ~80% "
                          f"of revenue — focus retention and stock there.")


# ---------------------------------------------------------------------------
# 6. Discount -> profit relationship (the key driver)
# ---------------------------------------------------------------------------
def chart_discount(df: pd.DataFrame) -> None:
    g = (df.groupby("discount")
           .agg(margin=("margin", "mean"), sales=("sales", "sum"),
                n=("order_id", "count"))
           .reset_index())

    fig, ax = plt.subplots(figsize=(13, 6.4))
    fig.subplots_adjust(top=0.80, bottom=0.12)
    vs.title_block(fig, "The Discount Trap",
                   "Average profit margin collapses — and turns negative — as discounts deepen")

    sns.regplot(data=df.sample(min(3000, len(df)), random_state=1),
                x="discount", y="margin", ax=ax, scatter_kws={"alpha": 0.12,
                "s": 18, "color": vs.PRIMARY, "rasterized": True},
                line_kws={"color": vs.WARN, "lw": 2.5})
    ax.scatter(g["discount"], g["margin"], s=80, color=vs.INK, zorder=5,
               label="Avg margin per discount level")
    ax.axhline(0, color=vs.WARN, ls="--", lw=1)
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=1))
    ax.xaxis.set_major_formatter(mticker.PercentFormatter(xmax=1))
    ax.set_xlabel("Discount")
    ax.set_ylabel("Profit margin")
    ax.legend(loc="upper right")

    # find break-even discount
    neg = g[g["margin"] < 0]
    breakeven = neg["discount"].min() if not neg.empty else None
    vs.footnote(fig)
    save(fig, "05_discount_profit_trap.png")
    if breakeven is not None:
        note("Break-even", f"Orders discounted at {breakeven*100:.0f}% or more are, on "
                           f"average, unprofitable. Cap discretionary discounts below this.")


# ---------------------------------------------------------------------------
# 7. Regional performance
# ---------------------------------------------------------------------------
def chart_regions(df: pd.DataFrame) -> None:
    piv = df.pivot_table(index="region", columns="category", values="sales",
                         aggfunc="sum", fill_value=0) / 1000
    reg = df.groupby("region").agg(sales=("sales", "sum"),
                                   profit=("profit", "sum")).sort_values("sales")

    fig, (axL, axR) = plt.subplots(1, 2, figsize=(13.5, 6),
                                   gridspec_kw={"width_ratios": [1.1, 1]})
    fig.subplots_adjust(top=0.80, bottom=0.12, wspace=0.35)
    vs.title_block(fig, "Regional Performance",
                   "Revenue mix by region (left) and profit contribution (right)")

    sns.heatmap(piv, ax=axL, cmap="crest", annot=True, fmt=".0f",
                linewidths=1.2, linecolor="white", cbar_kws={"label": "Revenue ($K)"})
    axL.set_xlabel(""); axL.set_ylabel("")
    axL.set_title("Revenue ($K) by region × category", loc="left", fontsize=11)

    axR.barh(reg.index, reg["profit"], color=vs.ACCENT)
    axR.xaxis.set_major_formatter(mticker.FuncFormatter(vs.money))
    axR.set_title("Profit by region", loc="left", fontsize=11)

    vs.footnote(fig)
    save(fig, "06_regional_performance.png")
    best = reg["sales"].idxmax()
    note("Geography", f"The {best} region leads on revenue; pair the heatmap with the "
                      f"interactive map to localise inventory and marketing.")


# ---------------------------------------------------------------------------
# 8. RFM customer segmentation
# ---------------------------------------------------------------------------
def compute_rfm(df: pd.DataFrame) -> pd.DataFrame:
    snapshot = df["order_date"].max() + pd.Timedelta(days=1)
    rfm = df.groupby("customer_id").agg(
        recency=("order_date", lambda x: (snapshot - x.max()).days),
        frequency=("order_id", "nunique"),
        monetary=("sales", "sum"),
    ).reset_index()

    rfm["R"] = pd.qcut(rfm["recency"], 5, labels=[5, 4, 3, 2, 1]).astype(int)
    rfm["F"] = pd.qcut(rfm["frequency"].rank(method="first"), 5,
                       labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["M"] = pd.qcut(rfm["monetary"], 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["score"] = rfm["R"] + rfm["F"] + rfm["M"]

    def seg(row):
        if row["R"] >= 4 and row["F"] >= 4:
            return "Champions"
        if row["F"] >= 4:
            return "Loyal"
        if row["R"] >= 4:
            return "Recent / New"
        if row["R"] <= 2 and row["F"] >= 3:
            return "At Risk"
        if row["R"] <= 2:
            return "Hibernating"
        return "Needs Attention"

    rfm["segment"] = rfm.apply(seg, axis=1)
    return rfm


def chart_rfm(df: pd.DataFrame) -> pd.DataFrame:
    rfm = compute_rfm(df)
    order = ["Champions", "Loyal", "Recent / New", "Needs Attention",
             "At Risk", "Hibernating"]
    pal = {"Champions": vs.ACCENT, "Loyal": vs.PRIMARY, "Recent / New": vs.GOLD,
           "Needs Attention": vs.PURPLE, "At Risk": vs.WARN, "Hibernating": vs.SLATE}

    fig, (axL, axR) = plt.subplots(1, 2, figsize=(13.5, 6.4),
                                   gridspec_kw={"width_ratios": [1.2, 1]})
    fig.subplots_adjust(top=0.80, bottom=0.13, wspace=0.30)
    vs.title_block(fig, "Customer Segmentation (RFM)",
                   "Recency · Frequency · Monetary — who to reward, who to win back")

    sns.scatterplot(data=rfm, x="recency", y="monetary", size="frequency",
                    hue="segment", palette=pal, hue_order=order, sizes=(20, 320),
                    alpha=0.75, ax=axL, edgecolor="white", linewidth=0.5,
                    rasterized=True)
    axL.set_xlabel("Recency (days since last order)")
    axL.set_ylabel("Monetary (lifetime revenue)")
    axL.yaxis.set_major_formatter(mticker.FuncFormatter(vs.money))
    axL.legend(title="Segment", loc="upper right", fontsize=8, title_fontsize=9)

    counts = rfm["segment"].value_counts().reindex(order).fillna(0)
    axR.barh(counts.index[::-1], counts.values[::-1],
             color=[pal[s] for s in counts.index[::-1]])
    axR.set_title("Customers per segment", loc="left", fontsize=11)
    for i, v in enumerate(counts.values[::-1]):
        axR.text(v + 2, i, f"{int(v)}", va="center", fontsize=9, color=vs.SLATE)

    vs.footnote(fig)
    save(fig, "07_rfm_segmentation.png")

    champ = rfm[rfm["segment"] == "Champions"]
    share = champ["monetary"].sum() / rfm["monetary"].sum()
    note("Customer value", f"{len(champ)} 'Champions' ({len(champ)/len(rfm)*100:.0f}% of "
                           f"customers) drive {share*100:.0f}% of revenue — protect them with loyalty perks.")
    return rfm


# ---------------------------------------------------------------------------
# 9. Cohort retention heatmap
# ---------------------------------------------------------------------------
def chart_cohort(df: pd.DataFrame) -> None:
    d = df.drop_duplicates(["customer_id", "order_id"]).copy()
    d["cohort"] = d.groupby("customer_id")["order_date"].transform("min").dt.to_period("M")
    d["order_period"] = d["order_date"].dt.to_period("M")
    d["cohort_index"] = ((d["order_period"].dt.year - d["cohort"].dt.year) * 12 +
                         (d["order_period"].dt.month - d["cohort"].dt.month))

    grp = d.groupby(["cohort", "cohort_index"])["customer_id"].nunique().reset_index()
    piv = grp.pivot(index="cohort", columns="cohort_index", values="customer_id")
    sizes = piv.iloc[:, 0]
    retention = piv.divide(sizes, axis=0) * 100

    # keep a readable window
    retention = retention.iloc[:, :13]
    retention.index = retention.index.strftime("%Y-%m")

    fig, ax = plt.subplots(figsize=(13.5, 8))
    fig.subplots_adjust(top=0.84, bottom=0.10, left=0.10)
    vs.title_block(fig, "Cohort Retention",
                   "% of each monthly signup cohort still purchasing N months later")
    sns.heatmap(retention, ax=ax, cmap="rocket_r", annot=False, vmin=0, vmax=60,
                linewidths=0.6, linecolor="white",
                cbar_kws={"label": "Retention %"})
    ax.set_xlabel("Months since first purchase")
    ax.set_ylabel("Signup cohort")
    vs.footnote(fig)
    save(fig, "08_cohort_retention.png")

    m1 = retention.iloc[:, 1].mean()
    note("Retention", f"On average ~{m1:.0f}% of new customers return the month after "
                      f"their first order; retention curves quantify lifecycle health.")


# ---------------------------------------------------------------------------
# 10. Correlation heatmap
# ---------------------------------------------------------------------------
def chart_correlation(df: pd.DataFrame) -> None:
    cols = ["sales", "profit", "quantity", "discount", "margin", "ship_days"]
    corr = df[cols].corr()
    mask = np.triu(np.ones_like(corr, dtype=bool))
    fig, ax = plt.subplots(figsize=(9.5, 8))
    fig.subplots_adjust(top=0.84, bottom=0.10)
    vs.title_block(fig, "What Moves Together",
                   "Correlation between transaction metrics")
    sns.heatmap(corr, mask=mask, cmap="vlag", center=0, annot=True, fmt=".2f",
                square=True, linewidths=1.0, linecolor="white",
                cbar_kws={"shrink": 0.7})
    vs.footnote(fig)
    save(fig, "09_correlation_matrix.png")
    note("Drivers", f"Discount and margin are strongly negatively correlated "
                    f"({corr.loc['discount', 'margin']:.2f}) — confirming the discount trap.")


# ---------------------------------------------------------------------------
# 11. Segment profile (small multiples)
# ---------------------------------------------------------------------------
def chart_segments(df: pd.DataFrame) -> None:
    g = df.groupby("segment").agg(
        revenue=("sales", "sum"),
        profit=("profit", "sum"),
        orders=("order_id", "nunique"),
        customers=("customer_id", "nunique"),
    )
    g["aov"] = g["revenue"] / g["orders"]
    g["margin"] = g["profit"] / g["revenue"]
    g = g.sort_values("revenue", ascending=False)
    cols = [vs.SEGMENT_COLORS[s] for s in g.index]

    fig, axes = plt.subplots(1, 4, figsize=(14, 5))
    fig.subplots_adjust(top=0.74, bottom=0.16, wspace=0.45)
    vs.title_block(fig, "Customer Segment Profiles",
                   "Comparing Consumer, Corporate and Home Office buyers")

    metrics = [("revenue", "Revenue", vs.money),
               ("aov", "Avg Order Value", vs.money),
               ("margin", "Profit Margin", lambda v, _=None: f"{v*100:.1f}%"),
               ("customers", "Customers", lambda v, _=None: f"{int(v)}")]
    for ax, (key, label, fmt) in zip(axes, metrics):
        ax.bar(g.index, g[key], color=cols)
        ax.set_title(label, loc="center", fontsize=11)
        ax.set_xticks(range(len(g.index)))
        ax.set_xticklabels(g.index, rotation=20, ha="right", fontsize=9)
        for i, v in enumerate(g[key]):
            ax.text(i, v, fmt(v), ha="center", va="bottom", fontsize=9,
                    color=vs.INK, fontweight="bold")
        ax.margins(y=0.18)
        ax.grid(axis="x")
    vs.footnote(fig)
    save(fig, "10_segment_profiles.png")

    top = g.index[0]
    note("Segments", f"{top} is the largest segment by revenue; Corporate's deeper "
                     f"discounts show up as a thinner margin in the comparison.")


# ---------------------------------------------------------------------------
def write_insights() -> None:
    path = os.path.join("outputs", "insights.md")
    lines = ["# Key Insights — Auto-generated from the data\n",
             f"_Generated by `static_charts.py` on run._\n"]
    for i, (title, text) in enumerate(INSIGHTS, 1):
        lines.append(f"{i}. **{title}.** {text}")
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"\n  wrote {path}")


def main() -> None:
    os.makedirs(CHART_DIR, exist_ok=True)
    vs.apply_theme()
    sns.set_palette(vs.SEQ)
    df = load()
    print(f"Loaded {len(df):,} rows. Building charts...\n")

    chart_kpis(df)
    chart_trend(df)
    chart_seasonality(df)
    chart_categories(df)
    chart_pareto(df)
    chart_discount(df)
    chart_regions(df)
    chart_rfm(df)
    chart_cohort(df)
    chart_correlation(df)
    chart_segments(df)

    write_insights()
    print("\nAll static charts complete.")


if __name__ == "__main__":
    main()
