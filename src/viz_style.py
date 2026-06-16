"""
Shared visual identity for the project.
A single, consistent theme makes a portfolio look intentional and polished.
"""

from __future__ import annotations

import matplotlib as mpl
import matplotlib.pyplot as plt

# Brand palette -------------------------------------------------------------
INK = "#1b1f3b"          # near-black navy for text
SLATE = "#5b6478"
PRIMARY = "#2d6cdf"      # blue
ACCENT = "#15b8a6"       # teal
WARN = "#f2545b"         # red / loss
GOLD = "#f4a259"
PURPLE = "#7b5ea7"
GRID = "#e6e8ef"
BG = "#ffffff"
PANEL = "#f7f8fc"

SEQ = ["#2d6cdf", "#15b8a6", "#f4a259", "#7b5ea7", "#f2545b", "#4cc9f0", "#90be6d"]
SEGMENT_COLORS = {
    "Consumer": PRIMARY,
    "Corporate": ACCENT,
    "Home Office": GOLD,
}
CATEGORY_COLORS = {
    "Technology": PRIMARY,
    "Furniture": GOLD,
    "Office Supplies": ACCENT,
}


def apply_theme() -> None:
    """Apply the global matplotlib theme."""
    mpl.rcParams.update({
        "figure.facecolor": BG,
        "axes.facecolor": BG,
        "savefig.facecolor": BG,
        "axes.edgecolor": GRID,
        "axes.linewidth": 1.0,
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": 0.9,
        "axes.axisbelow": True,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titlesize": 15,
        "axes.titleweight": "bold",
        "axes.titlecolor": INK,
        "axes.labelcolor": SLATE,
        "axes.labelsize": 11,
        "text.color": INK,
        "xtick.color": SLATE,
        "ytick.color": SLATE,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
        "font.family": "DejaVu Sans",
        "font.size": 11,
        "legend.frameon": False,
        "legend.fontsize": 10,
        "figure.dpi": 110,
        "savefig.dpi": 150,
        "savefig.bbox": "tight",
    })


def title_block(fig, title: str, subtitle: str = "") -> None:
    """Add a left-aligned headline + subtitle, editorial style."""
    fig.text(0.012, 0.98, title, ha="left", va="top",
             fontsize=18, fontweight="bold", color=INK)
    if subtitle:
        fig.text(0.012, 0.935, subtitle, ha="left", va="top",
                 fontsize=11.5, color=SLATE)


def footnote(fig, text: str = "Source: synthetic e-commerce dataset  ·  Built with Matplotlib & Seaborn") -> None:
    fig.text(0.012, 0.005, text, ha="left", va="bottom", fontsize=8.5, color=SLATE)


def money(x, _pos=None) -> str:
    ax = abs(x)
    if ax >= 1e9:
        return f"${x/1e9:.1f}B"
    if ax >= 1e6:
        return f"${x/1e6:.1f}M"
    if ax >= 1e4:
        return f"${x/1e3:.0f}K"
    return f"${x:,.0f}"
