"""
analyzer.py
-----------
Calculates KPIs and business metrics from the cleaned sales DataFrame.
"""

import pandas as pd
from typing import Dict, Any


def calculate_kpis(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Compute key performance indicators from the cleaned sales data.

    Returns a dictionary with:
        - total_sales
        - average_sales
        - highest_sale        (value)
        - lowest_sale         (value)
        - total_quantity
        - best_product        (by total sales revenue)
        - top_volume_product  (by total quantity sold)
        - sales_by_product    (Series)
        - quantity_by_product (Series)
        - daily_sales         (Series, indexed by date)
        - product_list        (list of unique products)
        - date_range          (tuple: first_date, last_date)
        - num_products        (int)
        - num_days            (int)
    """
    if df.empty:
        raise ValueError("DataFrame is empty — cannot calculate KPIs.")

    total_sales: float = df["Sales"].sum()
    average_sales: float = df["Sales"].mean()
    highest_sale: float = df["Sales"].max()
    lowest_sale: float = df["Sales"].min()
    total_quantity: int = int(df["Quantity"].sum())

    # Sales grouped by product
    sales_by_product: pd.Series = (
        df.groupby("Product")["Sales"].sum().sort_values(ascending=False)
    )
    quantity_by_product: pd.Series = (
        df.groupby("Product")["Quantity"].sum().sort_values(ascending=False)
    )

    best_product: str = sales_by_product.idxmax()
    top_volume_product: str = quantity_by_product.idxmax()

    # Daily sales trend
    daily_sales: pd.Series = df.groupby("Date")["Sales"].sum()

    # Date range
    first_date = df["Date"].min()
    last_date = df["Date"].max()
    num_days = (last_date - first_date).days + 1

    product_list = sorted(df["Product"].unique().tolist())
    num_products = len(product_list)

    # Product with lowest revenue (excluding zero)
    worst_product: str = sales_by_product.idxmin()

    kpis = {
        "total_sales": total_sales,
        "average_sales": average_sales,
        "highest_sale": highest_sale,
        "lowest_sale": lowest_sale,
        "total_quantity": total_quantity,
        "best_product": best_product,
        "top_volume_product": top_volume_product,
        "worst_product": worst_product,
        "sales_by_product": sales_by_product,
        "quantity_by_product": quantity_by_product,
        "daily_sales": daily_sales,
        "product_list": product_list,
        "date_range": (first_date, last_date),
        "num_products": num_products,
        "num_days": num_days,
    }

    _print_kpis(kpis)
    return kpis


def _print_kpis(kpis: Dict[str, Any]) -> None:
    """Pretty-print KPI summary to the console."""
    sep = "-" * 40
    print(f"\n{sep}")
    print("  [KPI] SALES KPI SUMMARY")
    print(sep)
    print(f"  Total Sales       : Rs.{kpis['total_sales']:>12,.0f}")
    print(f"  Average Sale      : Rs.{kpis['average_sales']:>12,.2f}")
    print(f"  Highest Single    : Rs.{kpis['highest_sale']:>12,.0f}")
    print(f"  Lowest Single     : Rs.{kpis['lowest_sale']:>12,.0f}")
    print(f"  Total Quantity    : {kpis['total_quantity']:>13,} units")
    print(f"  Best Product (Rs.): {kpis['best_product']}")
    print(f"  Best Product (Vol): {kpis['top_volume_product']}")
    print(f"  Worst Product     : {kpis['worst_product']}")
    print(f"  Reporting Period  : {kpis['date_range'][0].date()} to {kpis['date_range'][1].date()}")
    print(f"  Products Tracked  : {kpis['num_products']}")
    print(sep)

    print("\n  Sales by Product:")
    for prod, val in kpis["sales_by_product"].items():
        bar_len = int((val / kpis["total_sales"]) * 30)
        bar = "#" * bar_len
        print(f"    {prod:<14} {bar:<30}  Rs.{val:,.0f}")
    print()


if __name__ == "__main__":
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from src.data_loader import load_and_clean

    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    df = load_and_clean(os.path.join(base, "data", "sales.csv"))
    kpis = calculate_kpis(df)
