"""
ai_summary.py
-------------
Uses the Google Gemini API to generate business insights from sales KPIs.
Uses the new google-genai SDK (google.genai).
Falls back to a static template if the API key is not configured.
"""

import os
from typing import Dict, Any

from dotenv import load_dotenv

load_dotenv()

try:
    from google import genai
    from google.genai import types as genai_types
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False


def _build_prompt(kpis: Dict[str, Any]) -> str:
    """Construct a detailed prompt from the KPI dictionary."""
    sbp = kpis["sales_by_product"]
    product_lines = "\n".join(
        f"  - {prod}: Rs.{val:,.0f}" for prod, val in sbp.items()
    )

    first, last = kpis["date_range"]

    prompt = f"""
You are an expert business analyst preparing a daily executive sales report.

Analyze the following sales data for {kpis['num_days']} days 
({first.strftime('%d %b %Y')} to {last.strftime('%d %b %Y')}):

OVERALL METRICS:
  - Total Revenue       : Rs.{kpis['total_sales']:,.0f}
  - Average Sale/Record : Rs.{kpis['average_sales']:,.2f}
  - Highest Single Sale : Rs.{kpis['highest_sale']:,.0f}
  - Lowest Single Sale  : Rs.{kpis['lowest_sale']:,.0f}
  - Total Units Sold    : {kpis['total_quantity']:,}

REVENUE BY PRODUCT:
{product_lines}

  - Best Revenue Product  : {kpis['best_product']}
  - Best Volume Product   : {kpis['top_volume_product']}
  - Lowest Revenue Product: {kpis['worst_product']}

Please provide:
1. EXECUTIVE SUMMARY  (3-4 sentences -- high-level overview)
2. 5 KEY INSIGHTS     (bullet points -- each insight must be data-driven and specific)
3. 3 RECOMMENDATIONS  (actionable, strategic suggestions based on the data)
4. RISK FACTORS       (2 potential risks or concerns to watch)

Format the output clearly with section headers. Keep the language professional yet concise.
""".strip()

    return prompt


def generate_ai_summary(kpis: Dict[str, Any]) -> str:
    """
    Call the Gemini API to generate business insights using google-genai SDK.

    Falls back to a meaningful static summary if:
      - google-genai is not installed, or
      - GEMINI_API_KEY is not set.

    Returns a formatted string of the AI insights.
    """
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not GENAI_AVAILABLE:
        print("Warning: google-genai not installed. Using static summary.")
        return _static_summary(kpis)

    if not api_key or api_key == "your_gemini_api_key_here":
        print("Warning: GEMINI_API_KEY not configured. Using static summary.")
        return _static_summary(kpis)

    try:
        client = genai.Client(api_key=api_key)
        prompt = _build_prompt(kpis)
        print("Calling Gemini API for AI insights...")

        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt,
            config=genai_types.GenerateContentConfig(
                temperature=0.7,
                max_output_tokens=1024,
            ),
        )

        summary = response.text.strip()
        print("AI insights generated successfully.")
        return summary

    except Exception as exc:
        print(f"Warning: Gemini API error: {exc}. Falling back to static summary.")
        return _static_summary(kpis)


def _static_summary(kpis: Dict[str, Any]) -> str:
    """
    Generate a rule-based summary when the Gemini API is unavailable.
    """
    sbp = kpis["sales_by_product"]
    first, last = kpis["date_range"]
    top3 = sbp.head(3)

    insights = []
    for rank, (prod, val) in enumerate(top3.items(), 1):
        pct = (val / kpis["total_sales"]) * 100
        insights.append(
            f"  * {prod} is #{rank} by revenue, contributing {pct:.1f}% "
            f"of total sales (Rs.{val:,.0f})."
        )

    insights.append(
        f"  * {kpis['top_volume_product']} leads in units sold "
        f"({kpis['quantity_by_product'].iloc[0]:,} units), "
        f"indicating strong demand volume even if revenue is lower."
    )
    insights.append(
        f"  * {kpis['worst_product']} has the lowest revenue. "
        f"Consider targeted promotions or bundling strategies."
    )

    summary = f"""
EXECUTIVE SUMMARY
-----------------
The sales period from {first.strftime('%d %b %Y')} to {last.strftime('%d %b %Y')} generated a total
revenue of Rs.{kpis['total_sales']:,.0f} across {kpis['num_products']} products over {kpis['num_days']} days.
{kpis['best_product']} was the dominant revenue driver, while {kpis['top_volume_product']} led in units sold.
The average revenue per transaction was Rs.{kpis['average_sales']:,.2f}.

KEY INSIGHTS
------------
{chr(10).join(insights)}
  * High-value products like {kpis['best_product']} show strong revenue per unit -- premium pricing strategy is working.
  * Increasing inventory for {kpis['best_product']} and {kpis['top_volume_product']} could significantly boost overall revenue.

RECOMMENDATIONS
---------------
  1. Increase stock and marketing budget for {kpis['best_product']} to capitalize on its high revenue contribution.
  2. Launch a volume-based discount or bundle deal for {kpis['top_volume_product']} to boost Average Order Value.
  3. Investigate why {kpis['worst_product']} underperforms -- consider price adjustments or pairing with top sellers.

RISK FACTORS
------------
  [!] Revenue concentration: If {kpis['best_product']} demand drops, overall revenue will be significantly impacted.
  [!] {kpis['worst_product']} has persistently low revenue -- it may be approaching end-of-life and should be reviewed.
""".strip()

    return summary


if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from src.data_loader import load_and_clean
    from src.analyzer import calculate_kpis

    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    df   = load_and_clean(os.path.join(base, "data", "sales.csv"))
    kpis = calculate_kpis(df)
    text = generate_ai_summary(kpis)
    print("\n" + "=" * 60)
    print(text)
    print("=" * 60)
