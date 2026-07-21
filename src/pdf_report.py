"""
pdf_report.py
-------------
Assembles a professional PDF sales report using ReportLab.
Includes: cover page, KPI table, charts, and AI insights.
"""

import os
from datetime import datetime
from typing import Dict, Any

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate,
    Paragraph, Spacer, Table, TableStyle,
    Image as RLImage, HRFlowable, PageBreak,
)


# ── Brand Colours ──────────────────────────────────────────────────────────────
PRIMARY   = colors.HexColor("#6C63FF")
SECONDARY = colors.HexColor("#FF6584")
DARK      = colors.HexColor("#1E1E2E")
MID       = colors.HexColor("#2D2D44")
LIGHT     = colors.HexColor("#E0E0E0")
WHITE     = colors.white
ACCENT    = colors.HexColor("#43D9AD")

W, H = A4  # 595 × 842 pt


# ── Header / Footer callbacks ──────────────────────────────────────────────────
def _header_footer(canvas, doc, company: str, report_date: str):
    canvas.saveState()

    # Header bar
    canvas.setFillColor(DARK)
    canvas.rect(0, H - 40 * mm, W, 40 * mm, fill=1, stroke=0)
    canvas.setFillColor(PRIMARY)
    canvas.rect(0, H - 42 * mm, W, 2 * mm, fill=1, stroke=0)

    # Company name
    canvas.setFont("Helvetica-Bold", 14)
    canvas.setFillColor(WHITE)
    canvas.drawString(20 * mm, H - 20 * mm, company)

    # Date
    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(LIGHT)
    canvas.drawRightString(W - 20 * mm, H - 20 * mm, report_date)

    # Footer bar
    canvas.setFillColor(MID)
    canvas.rect(0, 0, W, 14 * mm, fill=1, stroke=0)
    canvas.setFillColor(ACCENT)
    canvas.rect(0, 14 * mm, W, 0.5 * mm, fill=1, stroke=0)

    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(LIGHT)
    canvas.drawString(20 * mm, 5 * mm, "AI Report Automation — Confidential")
    canvas.drawRightString(W - 20 * mm, 5 * mm, f"Page {doc.page}")

    canvas.restoreState()


# ── Style helpers ──────────────────────────────────────────────────────────────
def _styles(base_styles):
    styles = {}
    styles["title"] = ParagraphStyle(
        "title", parent=base_styles["Title"],
        fontSize=28, textColor=WHITE, alignment=TA_CENTER,
        spaceAfter=6,
    )
    styles["subtitle"] = ParagraphStyle(
        "subtitle", parent=base_styles["Normal"],
        fontSize=13, textColor=LIGHT, alignment=TA_CENTER,
        spaceAfter=4,
    )
    styles["section"] = ParagraphStyle(
        "section", parent=base_styles["Normal"],
        fontSize=14, textColor=WHITE, fontName="Helvetica-Bold",
        spaceAfter=8, spaceBefore=14,
        borderPad=4,
    )
    styles["body"] = ParagraphStyle(
        "body", parent=base_styles["Normal"],
        fontSize=10, textColor=LIGHT,
        leading=16, spaceAfter=6,
    )
    styles["insight"] = ParagraphStyle(
        "insight", parent=base_styles["Normal"],
        fontSize=10, textColor=LIGHT,
        leading=16, spaceAfter=4, leftIndent=10,
    )
    return styles


# ── Cover Page ─────────────────────────────────────────────────────────────────
def _cover_page(story, kpis, styles, company, report_date):
    # Big vertical spacer so content starts mid-page
    story.append(Spacer(1, 35 * mm))

    story.append(Paragraph("Daily Sales Report", styles["title"]))
    story.append(Spacer(1, 3 * mm))

    first, last = kpis["date_range"]
    date_range_str = f"{first.strftime('%d %b %Y')} — {last.strftime('%d %b %Y')}"
    story.append(Paragraph(date_range_str, styles["subtitle"]))
    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph(company, styles["subtitle"]))
    story.append(Spacer(1, 10 * mm))

    story.append(HRFlowable(width="80%", thickness=2, color=PRIMARY, hAlign="CENTER"))
    story.append(Spacer(1, 10 * mm))

    # Quick-glance KPI cards as a table
    kpi_data = [
        ["Total Revenue", f"₹{kpis['total_sales']:,.0f}"],
        ["Avg Revenue / Record", f"₹{kpis['average_sales']:,.2f}"],
        ["Total Units Sold", f"{kpis['total_quantity']:,}"],
        ["Best Product", kpis["best_product"]],
        ["Days Analysed", str(kpis["num_days"])],
        ["Products Tracked", str(kpis["num_products"])],
    ]

    tbl = Table(kpi_data, colWidths=[80 * mm, 80 * mm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0), PRIMARY),
        ("BACKGROUND",    (0, 2), (-1, 2), MID),
        ("BACKGROUND",    (0, 4), (-1, 4), MID),
        ("TEXTCOLOR",     (0, 0), (-1, -1), WHITE),
        ("FONTNAME",      (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME",      (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE",      (0, 0), (-1, -1), 11),
        ("ALIGN",         (1, 0), (1, -1), "RIGHT"),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUND", (0, 0), (-1, -1), [DARK, MID]),
        ("TOPPADDING",    (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING",   (0, 0), (-1, -1), 12),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 12),
        ("LINEBELOW",     (0, 0), (-1, -1), 0.5, GRID_COLOR := colors.HexColor("#3A3A5C")),
        ("BOX",           (0, 0), (-1, -1), 1, PRIMARY),
    ]))
    story.append(tbl)
    story.append(PageBreak())


# ── Product Breakdown Table ────────────────────────────────────────────────────
def _product_table(story, kpis, styles):
    story.append(Paragraph("Product Breakdown", styles["section"]))
    story.append(HRFlowable(width="100%", thickness=1, color=PRIMARY))
    story.append(Spacer(1, 4 * mm))

    header = ["Product", "Revenue (₹)", "Quantity", "Revenue Share"]
    rows   = [header]

    total_sales = kpis["total_sales"]
    for prod in kpis["product_list"]:
        rev = kpis["sales_by_product"].get(prod, 0)
        qty = kpis["quantity_by_product"].get(prod, 0)
        pct = (rev / total_sales * 100) if total_sales else 0
        rows.append([prod, f"₹{rev:,.0f}", f"{int(qty):,}", f"{pct:.1f}%"])

    col_w = [55 * mm, 45 * mm, 35 * mm, 35 * mm]
    tbl   = Table(rows, colWidths=col_w)

    grid  = colors.HexColor("#3A3A5C")
    tbl.setStyle(TableStyle([
        # Header row
        ("BACKGROUND",    (0, 0), (-1, 0), PRIMARY),
        ("TEXTCOLOR",     (0, 0), (-1, 0), WHITE),
        ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, 0), 11),
        # Data rows
        ("FONTNAME",      (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE",      (0, 1), (-1, -1), 10),
        ("TEXTCOLOR",     (0, 1), (-1, -1), LIGHT),
        ("ROWBACKGROUND", (0, 1), (-1, -1), [DARK, MID]),
        # Alignment
        ("ALIGN",         (1, 0), (-1, -1), "RIGHT"),
        ("ALIGN",         (0, 0), (0, -1), "LEFT"),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        # Padding
        ("TOPPADDING",    (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING",   (0, 0), (-1, -1), 10),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 10),
        # Borders
        ("GRID",          (0, 0), (-1, -1), 0.4, grid),
        ("BOX",           (0, 0), (-1, -1), 1, PRIMARY),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 6 * mm))


# ── Charts ─────────────────────────────────────────────────────────────────────
def _charts_section(story, chart_paths: Dict[str, str], styles):
    story.append(Paragraph("Visual Analytics", styles["section"]))
    story.append(HRFlowable(width="100%", thickness=1, color=PRIMARY))
    story.append(Spacer(1, 4 * mm))

    chart_labels = {
        "bar":  "Sales Revenue by Product (Bar Chart)",
        "pie":  "Revenue Share by Product (Pie Chart)",
        "line": "Daily Sales Revenue Trend (Line Chart)",
    }

    for key, label in chart_labels.items():
        path = chart_paths.get(key)
        if path and os.path.exists(path):
            story.append(Paragraph(label, styles["body"]))
            img = RLImage(path, width=160 * mm, height=88 * mm)
            story.append(img)
            story.append(Spacer(1, 6 * mm))


# ── AI Insights ────────────────────────────────────────────────────────────────
def _ai_section(story, ai_text: str, styles):
    story.append(PageBreak())
    story.append(Paragraph("AI-Generated Insights", styles["section"]))
    story.append(HRFlowable(width="100%", thickness=1, color=SECONDARY))
    story.append(Spacer(1, 4 * mm))

    # Render each line preserving formatting
    for line in ai_text.split("\n"):
        line = line.strip()
        if not line:
            story.append(Spacer(1, 3 * mm))
        elif line.startswith("─") or line.startswith("═"):
            story.append(HRFlowable(width="100%", thickness=0.5,
                                    color=colors.HexColor("#3A3A5C")))
        elif line.isupper() and len(line) < 60:
            story.append(Paragraph(line, styles["section"]))
        else:
            story.append(Paragraph(line, styles["insight"]))


# ── Main entry point ───────────────────────────────────────────────────────────
def generate_pdf(
    kpis: Dict[str, Any],
    chart_paths: Dict[str, str],
    ai_summary: str,
    reports_dir: str,
    company: str = "Acme Corp",
    filename: str = "sales_report.pdf",
) -> str:
    """
    Build the full PDF report and save it to reports_dir.

    Returns the absolute path to the generated PDF.
    """
    os.makedirs(reports_dir, exist_ok=True)

    report_date = datetime.now().strftime("%A, %d %B %Y  %I:%M %p")
    pdf_path    = os.path.join(reports_dir, filename)

    # Document template with custom header/footer
    doc = BaseDocTemplate(
        pdf_path,
        pagesize=A4,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=48 * mm,
        bottomMargin=20 * mm,
    )

    frame = Frame(
        doc.leftMargin,
        doc.bottomMargin,
        doc.width,
        doc.height,
        id="main",
    )

    def _hf(canvas, doc_ref):
        _header_footer(canvas, doc_ref, company, report_date)

    template = PageTemplate(id="main", frames=[frame], onPage=_hf)
    doc.addPageTemplates([template])

    base_styles = getSampleStyleSheet()
    styles = _styles(base_styles)

    story = []

    # 1. Cover / KPI overview
    _cover_page(story, kpis, styles, company, report_date)

    # 2. Product breakdown table
    _product_table(story, kpis, styles)

    # 3. Charts
    _charts_section(story, chart_paths, styles)

    # 4. AI Insights
    _ai_section(story, ai_summary, styles)

    doc.build(story)
    print(f"[OK] PDF report saved -> {pdf_path}")
    return pdf_path


if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from src.data_loader import load_and_clean
    from src.analyzer   import calculate_kpis
    from src.charts     import generate_all_charts
    from src.ai_summary import generate_ai_summary

    base        = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    df          = load_and_clean(os.path.join(base, "data", "sales.csv"))
    kpis        = calculate_kpis(df)
    chart_paths = generate_all_charts(kpis, os.path.join(base, "charts"))
    ai_text     = generate_ai_summary(kpis)

    generate_pdf(kpis, chart_paths, ai_text, os.path.join(base, "reports"),
                 company="Acme Corp")
