# 📊 E-Commerce Analytics & Data Storytelling

> **Task 3 — Data Visualization.** An end-to-end analytics case study that turns
> 5,000+ raw sales transactions into a clear, decision-ready story — built with
> **Python, Pandas, Matplotlib, Seaborn & Plotly**.

This project doesn't just draw charts. It follows the full workflow of a working
data analyst: **generate data → explore → find insights → visualise → recommend
action** — and packages the result as both a set of polished static visuals and a
fully interactive browser dashboard.

---

## 🎯 The Business Question

> *"We're a growing e-commerce retailer. Revenue is up — so why is profit so thin?
> Where do we make money, where do we leak it, and which customers actually matter?"*

Every visual below was built to answer a piece of that question.

---

## 🧭 Executive Scorecard

A single glance at four years of performance: revenue, profit, margin, and the
customer base — with the monthly revenue trend underneath.

![Executive scorecard](outputs/charts/00_executive_scorecard.svg)

**The headline tension:** revenue grew **+44% year-over-year**, but the company
keeps only a **3.2% profit margin**. The rest of this analysis explains why — and
what to do about it.

---

## 📈 1. Growth & Seasonality

![Revenue and profit trend](outputs/charts/01_revenue_profit_trend.svg)

Revenue climbs steadily, but profit stays flat and even dips into the red in some
months — a classic sign that growth is being *bought* with discounts.

![Seasonality heatmap](outputs/charts/02_seasonality_heatmap.svg)

The seasonality signature is unmistakable: **November–December light up every
year**. Action: pre-position inventory and staffing for Q4, and protect margin
exactly when discount pressure is highest.

---

## 💸 2. Where Money Comes From — and Where It Leaks

![Category breakdown](outputs/charts/03_category_breakdown.svg)

Technology drives revenue, but several **Furniture sub-categories (Tables, Chairs,
Bookcases) post negative profit.** They're selling — they're just selling at a
loss.

![Pareto analysis](outputs/charts/04_pareto_analysis.svg)

The **Pareto (80/20) rule** holds: a small handful of sub-categories generate ~80%
of revenue. Focus inventory, marketing, and retention spend there.

---

## 🪤 3. The Root Cause: The Discount Trap

![Discount profit trap](outputs/charts/05_discount_profit_trap.svg)

This is the single most important chart in the deck. As discounts deepen, **average
profit margin falls in a near-perfect straight line and crosses into negative
territory around the 25% discount mark.**

> **Recommendation:** cap discretionary discounts below 25%, and require approval
> for anything deeper. The correlation matrix confirms it — discount vs. margin
> correlate at **-0.81**.

![Correlation matrix](outputs/charts/09_correlation_matrix.svg)

---

## 🗺️ 4. Geography & Customers

![Regional performance](outputs/charts/06_regional_performance.svg)

Revenue and profit vary by region — pair this with the **interactive choropleth
map** in the dashboard to localise decisions down to the state level.

### Customer Segmentation (RFM)

![RFM segmentation](outputs/charts/07_rfm_segmentation.svg)

Using **Recency, Frequency & Monetary** scoring, customers split into actionable
groups. A small cohort of **"Champions" (~19% of customers) drives ~34% of
revenue** — these are the people to protect with loyalty perks. "At Risk" and
"Hibernating" customers are clear win-back targets.

### Cohort Retention

![Cohort retention](outputs/charts/08_cohort_retention.svg)

Each row is a monthly signup cohort; each column is how many came back N months
later. Retention curves like these quantify customer lifecycle health and reveal
whether product/marketing changes are improving loyalty over time.

### Segment Profiles

![Segment profiles](outputs/charts/10_segment_profiles.svg)

Consumer, Corporate, and Home Office buyers behave differently — Corporate's larger
baskets come with deeper discounts and thinner margins.

---

## 🖥️ Interactive Dashboard

A **fully interactive HTML dashboard** (no server needed — just open it in a
browser; Plotly loads from CDN). Hover, zoom, and drill into a US revenue map,
treemaps, and trend lines.

```bash
# After running the pipeline, open:
outputs/dashboard.html
```

Features: KPI tiles · US choropleth revenue map · interactive revenue/profit trend
· product treemap (size = revenue, colour = profit) · segment sunburst · discount
driver chart.

---

## 🧠 Key Insights (auto-generated from the data)

The analysis script writes a fresh insights summary on every run to
[`outputs/insights.md`](outputs/insights.md). Highlights:

1. **Growth without margin** — +44% YoY revenue, but only 3.2% profit margin.
2. **The discount trap** — orders discounted ≥25% are unprofitable on average.
3. **Margin leaks** — specific Furniture sub-categories lose money on every sale.
4. **Concentration** — ~80% of revenue comes from a few sub-categories (Pareto).
5. **Champions matter** — ~19% of customers drive ~34% of revenue.
6. **Seasonality** — December runs ~58% above an average month.

---

## 🚀 How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the whole pipeline (data → charts → dashboard)
python run_all.py
```

That regenerates everything: the dataset, all 11 static charts in
`outputs/charts/`, the insights file, and the interactive `outputs/dashboard.html`.

You can also run any stage on its own:

```bash
python src/data_generator.py   # create data/ecommerce_sales.csv
python src/static_charts.py     # build the static chart suite
python src/dashboard.py         # build the interactive dashboard
```

---

## 🗂️ Project Structure

```
task3/
├── README.md                  # this file — the data story
├── requirements.txt
├── run_all.py                 # one-command pipeline
├── src/
│   ├── data_generator.py      # realistic synthetic dataset (reproducible)
│   ├── viz_style.py           # shared brand theme & helpers
│   ├── static_charts.py       # 11 Matplotlib/Seaborn charts + insights
│   └── dashboard.py           # interactive Plotly dashboard
├── data/
│   └── ecommerce_sales.csv    # generated transaction-level data
└── outputs/
    ├── charts/                # chart visualisations (PNG + SVG)
    ├── insights.md            # auto-written findings
    └── dashboard.html         # interactive dashboard
```

---

## 🛠️ Techniques Demonstrated

| Area | What's shown |
|------|--------------|
| **Data wrangling** | Pandas group-bys, pivots, time resampling, feature engineering |
| **Statistical viz** | Regression scatter, correlation matrix, distribution analysis |
| **Customer analytics** | RFM segmentation, cohort retention analysis |
| **Business analysis** | Pareto/ABC, margin/discount analysis, KPI design |
| **Design** | Consistent theme, editorial titling, colour with meaning (red = loss) |
| **Interactivity** | Plotly choropleth, treemap, sunburst, unified hover, responsive layout |
| **Engineering** | Modular, reproducible, one-command pipeline |

---

## 📦 About the Data

The dataset is **synthetically generated** (`src/data_generator.py`, fixed random
seed) so the project is **100% reproducible** with zero external downloads. It's
intentionally modelled on real-world retail dynamics — seasonality, year-over-year
growth, segment behaviour, repeat-purchase retention, and a realistic
discount→profit trade-off — so the insights mirror what you'd find in genuine
e-commerce data.

---

*Built as a data-analytics portfolio piece — transforming raw data into visuals
that drive decisions.*
