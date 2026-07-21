"""
main.py
-------
Entry point for the AI Report Automation pipeline.

Usage:
    python src/main.py             # Run once immediately
    python src/main.py --schedule  # Schedule daily at 09:00 AM
    python src/main.py --dry-run   # Run but skip email sending
"""

import os
import sys
import io
import time
import argparse
from datetime import datetime

# ── Force UTF-8 stdout on Windows (handles emoji in print statements) ──────────
if sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
if sys.stderr.encoding.lower() != "utf-8":
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# Ensure src/ is on the path when run from project root
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from dotenv import load_dotenv

load_dotenv()

from src.data_loader  import load_and_clean
from src.analyzer     import calculate_kpis
from src.charts       import generate_all_charts
from src.ai_summary   import generate_ai_summary
from src.pdf_report   import generate_pdf
from src.email_sender import send_report_email

# ── Configuration ──────────────────────────────────────────────────────────────
BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE   = os.path.join(BASE_DIR, "data", "sales.csv")
CHARTS_DIR  = os.path.join(BASE_DIR, "charts")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
COMPANY     = os.getenv("COMPANY_NAME", "Acme Corp")
SCHEDULE_AT = "09:00"   # Daily schedule time (24-hour format)


# ── Pipeline ───────────────────────────────────────────────────────────────────
def run_pipeline(data_file: str = DATA_FILE, dry_run: bool = False) -> dict:
    """
    Execute the full report automation pipeline:
      1. Load & clean data
      2. Analyse KPIs
      3. Generate charts
      4. Get AI insights
      5. Build PDF report
      6. Email the report

    Args:
        data_file : Path to the CSV/Excel sales file.
        dry_run   : If True, build everything but skip sending the email.

    Returns:
        A result dictionary with keys: pdf_path, kpis, ai_summary, chart_paths, emailed.
    """
    banner("Starting AI Report Automation Pipeline")

    # ── Step 1 & 2: Load + Clean ───────────────────────────────────────────────
    step("Loading & Cleaning Data")
    df = load_and_clean(data_file)

    # ── Step 3: Analyse ────────────────────────────────────────────────────────
    step("Analysing KPIs")
    kpis = calculate_kpis(df)

    # ── Step 4: Charts ────────────────────────────────────────────────────────
    step("Generating Charts")
    chart_paths = generate_all_charts(kpis, CHARTS_DIR)

    # ── Step 5: AI Summary ────────────────────────────────────────────────────
    step("Generating AI Insights")
    ai_text = generate_ai_summary(kpis)

    # ── Step 6: PDF Report ────────────────────────────────────────────────────
    step("Building PDF Report")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    pdf_name  = f"sales_report_{timestamp}.pdf"
    pdf_path  = generate_pdf(
        kpis, chart_paths, ai_text, REPORTS_DIR,
        company=COMPANY,
        filename=pdf_name,
    )

    # ── Step 7: Email ──────────────────────────────────────────────────────────
    step("Sending Email")
    emailed = send_report_email(pdf_path, kpis=kpis, company=COMPANY, dry_run=dry_run)

    banner("Pipeline Complete ✅")
    print(f"  PDF   : {pdf_path}")
    print(f"  Email : {'Sent' if emailed else 'Skipped / Failed'}")
    print()

    return {
        "pdf_path":    pdf_path,
        "kpis":        kpis,
        "ai_summary":  ai_text,
        "chart_paths": chart_paths,
        "emailed":     emailed,
    }


# ── Helpers ────────────────────────────────────────────────────────────────────
def banner(text: str) -> None:
    sep = "=" * (len(text) + 6)
    print(f"\n{sep}")
    print(f"   {text}")
    print(f"{sep}")


def step(text: str) -> None:
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"\n[{ts}]  >>  {text} ...")


# ── Scheduler ──────────────────────────────────────────────────────────────────
def run_scheduler(dry_run: bool = False) -> None:
    """Run the pipeline once immediately, then schedule it daily."""
    try:
        import schedule
    except ImportError:
        print("❌  'schedule' package not installed. Run: pip install schedule")
        sys.exit(1)

    print(f"⏰  Scheduler started. Next run daily at {SCHEDULE_AT}")
    print("    Press Ctrl+C to stop.\n")

    # Run immediately on start
    run_pipeline(dry_run=dry_run)

    # Then schedule recurring
    schedule.every().day.at(SCHEDULE_AT).do(run_pipeline, dry_run=dry_run)

    while True:
        schedule.run_pending()
        time.sleep(60)   # check every minute


# ── CLI ────────────────────────────────────────────────────────────────────────
def main() -> None:
    parser = argparse.ArgumentParser(
        description="AI Report Automation — Daily Sales Pipeline"
    )
    parser.add_argument(
        "--schedule",
        action="store_true",
        help=f"Run pipeline immediately, then daily at {SCHEDULE_AT}",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run the full pipeline but skip email sending",
    )
    parser.add_argument(
        "--file",
        default=DATA_FILE,
        help="Path to the sales CSV/Excel file",
    )
    args = parser.parse_args()

    if args.schedule:
        run_scheduler(dry_run=args.dry_run)
    else:
        run_pipeline(data_file=args.file, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
