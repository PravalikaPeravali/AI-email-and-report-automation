"""
charts.py
---------
Generates Bar, Pie, and Line charts from sales KPI data.
Saves all charts to the /charts directory.
"""

import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # non-interactive backend (safe for servers / Streamlit)
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from typing import Dict, Any


# ── Colour palette ────────────────────────────────────────────────────────────
PALETTE = [
    "#6C63FF", "#FF6584", "#43D9AD", "#FFB347", "#3EC1D3",
    "#F67280", "#C06C84", "#355C7D", "#F8B500", "#2ECC71",
]
BG_COLOR   = "#1E1E2E"
TEXT_COLOR = "#E0E0E0"
GRID_COLOR = "#3A3A5C"


def _apply_dark_style(fig: plt.Figure, ax: plt.Axes) -> None:
    """Apply a consistent dark-mode look to a figure/axes pair."""
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)
    ax.tick_params(colors=TEXT_COLOR, labelsize=10)
    ax.xaxis.label.set_color(TEXT_COLOR)
    ax.yaxis.label.set_color(TEXT_COLOR)
    ax.title.set_color(TEXT_COLOR)
    for spine in ax.spines.values():
        spine.set_edgecolor(GRID_COLOR)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:,.0f}"))


def generate_bar_chart(
    sales_by_product: pd.Series,
    charts_dir: str,
    filename: str = "bar_chart.png",
) -> str:
    """
    Horizontal bar chart: Sales revenue per product.

    Returns the absolute path to the saved image.
    """
    fig, ax = plt.subplots(figsize=(9, 5))
    products = sales_by_product.index.tolist()
    values   = sales_by_product.values
    colors   = PALETTE[: len(products)]

    bars = ax.barh(products, values, color=colors, edgecolor="none", height=0.55)

    # Value labels on bars
    for bar, val in zip(bars, values):
        ax.text(
            bar.get_width() + max(values) * 0.01,
            bar.get_y() + bar.get_height() / 2,
            f"₹{val:,.0f}",
            va="center", ha="left",
            color=TEXT_COLOR, fontsize=9, fontweight="bold",
        )

    ax.set_xlabel("Revenue (₹)", fontsize=11)
    ax.set_title("Sales Revenue by Product", fontsize=14, fontweight="bold", pad=15)
    ax.invert_yaxis()
    ax.grid(axis="x", color=GRID_COLOR, linestyle="--", linewidth=0.6)
    ax.set_axisbelow(True)
    _apply_dark_style(fig, ax)

    path = os.path.join(charts_dir, filename)
    plt.tight_layout()
    plt.savefig(path, dpi=150, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close(fig)
    print(f"  📊  Bar chart saved  → {path}")
    return path


def generate_pie_chart(
    sales_by_product: pd.Series,
    charts_dir: str,
    filename: str = "pie_chart.png",
) -> str:
    """
    Exploded pie chart: Revenue share per product.

    Returns the absolute path to the saved image.
    """
    fig, ax = plt.subplots(figsize=(7, 7))
    products = sales_by_product.index.tolist()
    values   = sales_by_product.values
    colors   = PALETTE[: len(products)]
    explode  = [0.04] * len(products)

    wedges, texts, autotexts = ax.pie(
        values,
        labels=products,
        autopct="%1.1f%%",
        colors=colors,
        explode=explode,
        startangle=140,
        pctdistance=0.82,
        wedgeprops={"edgecolor": BG_COLOR, "linewidth": 2},
    )

    for text in texts:
        text.set_color(TEXT_COLOR)
        text.set_fontsize(10)
    for autotext in autotexts:
        autotext.set_color(BG_COLOR)
        autotext.set_fontsize(9)
        autotext.set_fontweight("bold")

    ax.set_title("Revenue Share by Product", fontsize=14, fontweight="bold",
                 color=TEXT_COLOR, pad=20)
    fig.patch.set_facecolor(BG_COLOR)

    path = os.path.join(charts_dir, filename)
    plt.tight_layout()
    plt.savefig(path, dpi=150, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close(fig)
    print(f"  📊  Pie chart saved  → {path}")
    return path


def generate_line_chart(
    daily_sales: pd.Series,
    charts_dir: str,
    filename: str = "line_chart.png",
) -> str:
    """
    Smooth line chart: Daily revenue trend over time.

    Returns the absolute path to the saved image.
    """
    fig, ax = plt.subplots(figsize=(10, 5))

    x = range(len(daily_sales))
    y = daily_sales.values
    labels = [d.strftime("%d %b") for d in daily_sales.index]

    ax.plot(x, y, color="#6C63FF", linewidth=2.5, marker="o",
            markersize=7, markerfacecolor="#FF6584", markeredgewidth=0,
            zorder=3)
    ax.fill_between(x, y, alpha=0.15, color="#6C63FF")

    # Annotate each point
    for xi, yi in zip(x, y):
        ax.text(xi, yi + max(y) * 0.015, f"₹{yi:,.0f}",
                ha="center", va="bottom", color=TEXT_COLOR,
                fontsize=8, fontweight="bold")

    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, rotation=30, ha="right")
    ax.set_xlabel("Date", fontsize=11)
    ax.set_ylabel("Revenue (₹)", fontsize=11)
    ax.set_title("Daily Sales Revenue Trend", fontsize=14, fontweight="bold", pad=15)
    ax.grid(color=GRID_COLOR, linestyle="--", linewidth=0.6)
    ax.set_axisbelow(True)
    _apply_dark_style(fig, ax)

    path = os.path.join(charts_dir, filename)
    plt.tight_layout()
    plt.savefig(path, dpi=150, bbox_inches="tight", facecolor=BG_COLOR)
    plt.close(fig)
    print(f"  📊  Line chart saved → {path}")
    return path


def generate_all_charts(kpis: Dict[str, Any], charts_dir: str) -> Dict[str, str]:
    """
    Generate all three charts and return a dict of {chart_name: file_path}.
    """
    os.makedirs(charts_dir, exist_ok=True)
    print("\n🎨  Generating charts...")

    paths = {
        "bar":  generate_bar_chart(kpis["sales_by_product"], charts_dir),
        "pie":  generate_pie_chart(kpis["sales_by_product"], charts_dir),
        "line": generate_line_chart(kpis["daily_sales"],    charts_dir),
    }

    print("✅  All charts generated.\n")
    return paths


if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from src.data_loader import load_and_clean
    from src.analyzer import calculate_kpis

    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    df   = load_and_clean(os.path.join(base, "data", "sales.csv"))
    kpis = calculate_kpis(df)
    generate_all_charts(kpis, os.path.join(base, "charts"))
