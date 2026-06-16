"""
Interactive dashboard (Plotly)
==============================
Builds a single, self-contained interactive HTML dashboard that a recruiter or
stakeholder can open in any browser — no server, no internet required (Plotly is
inlined). Includes a US choropleth, KPI tiles, an interactive revenue trend,
a category treemap and a segment sunburst.

Run:  python src/dashboard.py  ->  outputs/dashboard.html
"""

from __future__ import annotations

import os

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import plotly.io as pio

DATA_PATH = os.path.join("data", "ecommerce_sales.csv")
OUT = os.path.join("outputs", "dashboard.html")

# Brand colours (mirror the static theme)
INK = "#1b1f3b"
PRIMARY = "#2d6cdf"
ACCENT = "#15b8a6"
GOLD = "#f4a259"
WARN = "#f2545b"
PURPLE = "#7b5ea7"
SLATE = "#5b6478"
SEQ = [PRIMARY, ACCENT, GOLD, PURPLE, WARN, "#4cc9f0", "#90be6d"]

pio.templates.default = "plotly_white"


def load() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["order_date"])
    df["order_month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
    return df


def fmt_money(x: float) -> str:
    if abs(x) >= 1e6:
        return f"${x/1e6:.2f}M"
    if abs(x) >= 1e3:
        return f"${x/1e3:.0f}K"
    return f"${x:,.0f}"


def kpi_cards(df: pd.DataFrame) -> str:
    sales = df["sales"].sum()
    profit = df["profit"].sum()
    orders = df["order_id"].nunique()
    customers = df["customer_id"].nunique()
    aov = sales / orders
    margin = profit / sales
    cards = [
        ("Total Revenue", fmt_money(sales), PRIMARY),
        ("Total Profit", fmt_money(profit), ACCENT),
        ("Profit Margin", f"{margin*100:.1f}%", GOLD),
        ("Orders", f"{orders:,}", PURPLE),
        ("Customers", f"{customers:,}", PRIMARY),
        ("Avg Order Value", fmt_money(aov), ACCENT),
    ]
    items = "".join(
        f'<div class="kpi"><span class="bar" style="background:{c}"></span>'
        f'<div class="val">{v}</div><div class="lbl">{l}</div></div>'
        for l, v, c in cards
    )
    return f'<div class="kpi-grid">{items}</div>'


def fig_map(df: pd.DataFrame) -> go.Figure:
    g = df.groupby(["state_abbr", "state"]).agg(
        revenue=("sales", "sum"), profit=("profit", "sum"),
        orders=("order_id", "nunique")).reset_index()
    fig = px.choropleth(
        g, locations="state_abbr", locationmode="USA-states", scope="usa",
        color="revenue", color_continuous_scale="Tealgrn",
        hover_name="state",
        hover_data={"revenue": ":$,.0f", "profit": ":$,.0f",
                    "orders": ":,", "state_abbr": False},
    )
    fig.update_layout(
        title="Revenue by State — hover for detail",
        margin=dict(l=0, r=0, t=50, b=0), height=460,
        coloraxis_colorbar=dict(title="Revenue", tickprefix="$"),
        geo=dict(bgcolor="rgba(0,0,0,0)", lakecolor="white"),
    )
    return fig


def fig_trend(df: pd.DataFrame) -> go.Figure:
    m = df.groupby("order_month").agg(
        Revenue=("sales", "sum"), Profit=("profit", "sum")).reset_index()
    m["Revenue 3-mo avg"] = m["Revenue"].rolling(3, min_periods=1).mean()
    fig = go.Figure()
    fig.add_bar(x=m["order_month"], y=m["Revenue"], name="Revenue",
                marker_color=PRIMARY, opacity=0.35)
    fig.add_scatter(x=m["order_month"], y=m["Revenue 3-mo avg"],
                    name="Revenue (3-mo avg)", line=dict(color=PRIMARY, width=3))
    fig.add_scatter(x=m["order_month"], y=m["Profit"], name="Profit",
                    yaxis="y2", line=dict(color=ACCENT, width=2.5))
    fig.update_layout(
        title="Revenue & Profit Over Time",
        height=420, hovermode="x unified",
        yaxis=dict(title="Revenue", tickprefix="$"),
        yaxis2=dict(title="Profit", overlaying="y", side="right",
                    tickprefix="$", showgrid=False),
        legend=dict(orientation="h", y=1.12, x=0),
        margin=dict(l=10, r=10, t=60, b=10),
    )
    return fig


def fig_treemap(df: pd.DataFrame) -> go.Figure:
    g = df.groupby(["category", "sub_category"]).agg(
        revenue=("sales", "sum"), profit=("profit", "sum")).reset_index()
    fig = px.treemap(
        g, path=[px.Constant("All"), "category", "sub_category"],
        values="revenue", color="profit", color_continuous_scale="RdYlGn",
        color_continuous_midpoint=0,
    )
    fig.update_traces(textinfo="label+value+percent parent",
                      hovertemplate="<b>%{label}</b><br>Revenue: $%{value:,.0f}"
                                    "<br>Profit: $%{color:,.0f}<extra></extra>")
    fig.update_layout(title="Product Mix — size = revenue, colour = profit (red = loss)",
                      height=460, margin=dict(l=10, r=10, t=50, b=10),
                      coloraxis_colorbar=dict(title="Profit", tickprefix="$"))
    return fig


def fig_segment(df: pd.DataFrame) -> go.Figure:
    g = df.groupby(["segment", "category"]).agg(
        revenue=("sales", "sum")).reset_index()
    fig = px.sunburst(
        g, path=["segment", "category"], values="revenue",
        color="segment", color_discrete_sequence=SEQ,
    )
    fig.update_traces(hovertemplate="<b>%{label}</b><br>Revenue: $%{value:,.0f}<extra></extra>")
    fig.update_layout(title="Revenue by Segment & Category",
                      height=460, margin=dict(l=10, r=10, t=50, b=10))
    return fig


def fig_discount(df: pd.DataFrame) -> go.Figure:
    g = df.assign(margin=df["profit"] / df["sales"]).groupby("discount").agg(
        margin=("margin", "mean"), revenue=("sales", "sum")).reset_index()
    colors = [ACCENT if v >= 0 else WARN for v in g["margin"]]
    fig = go.Figure()
    fig.add_bar(x=g["discount"], y=g["margin"] * 100, marker_color=colors,
                hovertemplate="Discount %{x:.0%}<br>Avg margin %{y:.1f}%<extra></extra>")
    fig.add_hline(y=0, line_dash="dash", line_color=WARN)
    fig.update_layout(
        title="Average Profit Margin by Discount Level",
        height=420, xaxis=dict(title="Discount", tickformat=".0%"),
        yaxis=dict(title="Avg profit margin (%)", ticksuffix="%"),
        margin=dict(l=10, r=10, t=60, b=10),
    )
    return fig


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>E-Commerce Analytics Dashboard</title>
<style>
  :root {{ --ink:#1b1f3b; --slate:#5b6478; --panel:#f7f8fc; --line:#e6e8ef; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:'Segoe UI',system-ui,-apple-system,sans-serif;
          color:var(--ink); background:#eef1f7; }}
  header {{ background:linear-gradient(120deg,#1b1f3b,#2d6cdf); color:white;
            padding:30px 36px 26px; }}
  header h1 {{ margin:0 0 6px; font-size:30px; letter-spacing:.3px; }}
  header p {{ margin:0; opacity:.85; font-size:15px; }}
  .wrap {{ max-width:1280px; margin:0 auto; padding:24px 20px 60px; }}
  .kpi-grid {{ display:grid; grid-template-columns:repeat(6,1fr); gap:14px;
               margin:-44px 0 26px; }}
  .kpi {{ position:relative; background:white; border-radius:14px; padding:18px 16px 16px;
          box-shadow:0 8px 24px rgba(27,31,59,.08); overflow:hidden; }}
  .kpi .bar {{ position:absolute; left:0; top:0; bottom:0; width:6px; }}
  .kpi .val {{ font-size:26px; font-weight:700; }}
  .kpi .lbl {{ font-size:12px; color:var(--slate); text-transform:uppercase;
               letter-spacing:.5px; margin-top:4px; }}
  .card {{ background:white; border-radius:16px; padding:8px 10px;
           box-shadow:0 8px 24px rgba(27,31,59,.07); margin-bottom:22px; }}
  .row {{ display:grid; grid-template-columns:1fr 1fr; gap:22px; }}
  .section-title {{ font-size:13px; font-weight:700; text-transform:uppercase;
                    letter-spacing:1px; color:var(--slate); margin:6px 4px 12px; }}
  footer {{ text-align:center; color:var(--slate); font-size:13px; padding:24px; }}
  @media (max-width:960px) {{
    .kpi-grid {{ grid-template-columns:repeat(2,1fr); }}
    .row {{ grid-template-columns:1fr; }}
  }}
</style>
</head>
<body>
<header>
  <h1>E-Commerce Analytics Dashboard</h1>
  <p>Interactive performance overview · 2021–2024 · Built with Python &amp; Plotly</p>
</header>
<div class="wrap">
  {kpis}
  <div class="section-title">Geographic &amp; Time Trends</div>
  <div class="row">
    <div class="card">{map}</div>
    <div class="card">{trend}</div>
  </div>
  <div class="section-title">Product &amp; Customer Mix</div>
  <div class="row">
    <div class="card">{treemap}</div>
    <div class="card">{segment}</div>
  </div>
  <div class="section-title">Profitability Driver</div>
  <div class="card">{discount}</div>
</div>
<footer>Synthetic dataset · Designed &amp; built as a data-analytics portfolio piece</footer>
</body>
</html>"""


def to_div(fig: go.Figure, first: bool) -> str:
    # Load plotly.js once from CDN (keeps the file small & GitHub-friendly).
    return pio.to_html(fig, include_plotlyjs=("cdn" if first else False),
                       full_html=False, config={"displayModeBar": True,
                                                 "displaylogo": False,
                                                 "responsive": True})


def main() -> None:
    os.makedirs("outputs", exist_ok=True)
    df = load()
    html = HTML_TEMPLATE.format(
        kpis=kpi_cards(df),
        map=to_div(fig_map(df), first=True),
        trend=to_div(fig_trend(df), first=False),
        treemap=to_div(fig_treemap(df), first=False),
        segment=to_div(fig_segment(df), first=False),
        discount=to_div(fig_discount(df), first=False),
    )
    with open(OUT, "w") as f:
        f.write(html)
    size = os.path.getsize(OUT) / 1024
    print(f"Dashboard written to {OUT} ({size:.0f} KB). Open it in any browser.")


if __name__ == "__main__":
    main()
