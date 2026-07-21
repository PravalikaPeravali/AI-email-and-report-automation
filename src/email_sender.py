"""
email_sender.py
---------------
Sends the generated PDF report via SMTP email with attachment.
Supports Gmail (with App Passwords) and any other SMTP provider.
"""

import os
import smtplib
from email.mime.application import MIMEApplication
from email.mime.multipart   import MIMEMultipart
from email.mime.text        import MIMEText
from datetime               import datetime

from dotenv import load_dotenv

load_dotenv()


def send_report_email(
    pdf_path: str,
    kpis: dict | None = None,
    receiver_email: str | None = None,
    sender_email: str | None = None,
    sender_password: str | None = None,
    smtp_server: str | None = None,
    smtp_port: int | None = None,
    company: str = "Acme Corp",
    dry_run: bool = False,
) -> bool:
    """
    Send the PDF report as an email attachment.

    Priority for settings: explicit args > .env variables > defaults.

    Args:
        pdf_path        : Absolute path to the PDF file.
        kpis            : Optional dict — used to embed a KPI summary in the body.
        receiver_email  : Recipient email address.
        sender_email    : Sender Gmail / SMTP address.
        sender_password : Gmail App Password (NOT your login password).
        smtp_server     : SMTP host (default: smtp.gmail.com).
        smtp_port       : SMTP port  (default: 587).
        company         : Company name in the email signature.
        dry_run         : If True, build the email but do NOT actually send it.

    Returns:
        True if sent (or dry-run succeeded), False on error.
    """
    # ── Resolve settings ───────────────────────────────────────────────────────
    sender_email    = sender_email    or os.getenv("SENDER_EMAIL",   "").strip()
    sender_password = sender_password or os.getenv("SENDER_PASSWORD","").strip()
    receiver_email  = receiver_email  or os.getenv("RECEIVER_EMAIL", "").strip()
    smtp_server     = smtp_server     or os.getenv("SMTP_SERVER",    "smtp.gmail.com")
    smtp_port       = smtp_port       or int(os.getenv("SMTP_PORT",  "587"))

    if not sender_email or not sender_password or not receiver_email:
        print(
            "⚠️   Email credentials not configured.\n"
            "    Set SENDER_EMAIL, SENDER_PASSWORD, and RECEIVER_EMAIL in your .env file."
        )
        return False

    if not os.path.exists(pdf_path):
        print(f"❌  PDF not found at: {pdf_path}")
        return False

    # ── Build email ────────────────────────────────────────────────────────────
    today    = datetime.now().strftime("%d %B %Y")
    subject  = f"📊 Daily Sales Report — {today} | {company}"
    filename = os.path.basename(pdf_path)

    # HTML body
    kpi_rows = ""
    if kpis:
        first, last = kpis["date_range"]
        kpi_rows = f"""
        <tr><td>Total Revenue</td>     <td><b>₹{kpis['total_sales']:,.0f}</b></td></tr>
        <tr><td>Avg Revenue</td>       <td>₹{kpis['average_sales']:,.2f}</td></tr>
        <tr><td>Total Units Sold</td>  <td>{kpis['total_quantity']:,}</td></tr>
        <tr><td>Best Product</td>      <td>{kpis['best_product']}</td></tr>
        <tr><td>Reporting Period</td>  <td>{first.strftime('%d %b')} – {last.strftime('%d %b %Y')}</td></tr>
        """

    html_body = f"""
    <html>
    <body style="font-family: Arial, sans-serif; background:#f4f4f4; padding:20px;">

      <div style="max-width:600px; margin:auto; background:#1E1E2E; border-radius:12px;
                  overflow:hidden; box-shadow:0 4px 20px rgba(0,0,0,0.3);">

        <!-- Header -->
        <div style="background:#6C63FF; padding:28px 30px 20px;">
          <h1 style="color:white; margin:0; font-size:22px;">📊 Daily Sales Report</h1>
          <p style="color:rgba(255,255,255,0.8); margin:6px 0 0;">{today} — {company}</p>
        </div>

        <!-- Body -->
        <div style="padding:28px 30px; color:#E0E0E0;">
          <p>Hello,</p>
          <p>
            Please find today's automated <b>Sales Report</b> attached as a PDF.
            Below is a quick snapshot of today's performance:
          </p>

          {'<table style="width:100%;border-collapse:collapse;margin:16px 0;">' + 
           '<tr style="background:#3A3A5C;"><th style="padding:10px;text-align:left;color:#6C63FF;">Metric</th><th style="padding:10px;text-align:right;color:#6C63FF;">Value</th></tr>' +
           kpi_rows.replace('<tr>', '<tr style="border-bottom:1px solid #3A3A5C;">').replace('<td>', '<td style="padding:9px 10px;">') +
           '</table>' if kpi_rows else ''}

          <p style="margin-top:20px;">
            The full PDF report with detailed charts and AI-generated insights is attached.
          </p>

          <p style="color:#43D9AD; font-size:12px; margin-top:24px;">
            This report was generated automatically by <b>AI Report Automation</b>.<br>
            Do not reply to this email.
          </p>
        </div>

        <!-- Footer -->
        <div style="background:#2D2D44; padding:16px 30px; text-align:center;">
          <p style="color:#888; font-size:11px; margin:0;">
            © {datetime.now().year} {company} · AI Report Automation
          </p>
        </div>

      </div>
    </body>
    </html>
    """

    # Plain-text fallback
    plain_body = (
        f"Hello,\n\n"
        f"Please find today's Daily Sales Report attached.\n\n"
        f"Total Revenue : ₹{kpis['total_sales']:,.0f}\n" if kpis else ""
        f"Generated by AI Report Automation.\n\n"
        f"Regards,\n{company}"
    )

    msg = MIMEMultipart("alternative")
    msg["From"]    = sender_email
    msg["To"]      = receiver_email
    msg["Subject"] = subject
    msg.attach(MIMEText(plain_body, "plain"))
    msg.attach(MIMEText(html_body,  "html"))

    # Attach PDF
    with open(pdf_path, "rb") as f:
        attachment = MIMEApplication(f.read(), _subtype="pdf")
        attachment.add_header(
            "Content-Disposition", "attachment", filename=filename
        )
        msg.attach(attachment)

    if dry_run:
        print(f"✅  [DRY RUN] Email built successfully.")
        print(f"    From    : {sender_email}")
        print(f"    To      : {receiver_email}")
        print(f"    Subject : {subject}")
        print(f"    PDF     : {filename}")
        return True

    # ── Send ───────────────────────────────────────────────────────────────────
    try:
        print(f"📧  Connecting to {smtp_server}:{smtp_port} ...")
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.ehlo()
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, receiver_email, msg.as_string())

        print(f"✅  Email sent successfully to {receiver_email}")
        return True

    except smtplib.SMTPAuthenticationError:
        print(
            "❌  SMTP Authentication failed.\n"
            "    For Gmail, use an App Password — not your account password.\n"
            "    Enable 2FA → Google Account → Security → App Passwords."
        )
        return False

    except Exception as exc:
        print(f"❌  Failed to send email: {exc}")
        return False


if __name__ == "__main__":
    # Quick dry-run test (no real email sent)
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from src.data_loader import load_and_clean
    from src.analyzer   import calculate_kpis

    base  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    df    = load_and_clean(os.path.join(base, "data", "sales.csv"))
    kpis  = calculate_kpis(df)
    dummy = os.path.join(base, "reports", "sales_report.pdf")

    send_report_email(
        pdf_path=dummy,
        kpis=kpis,
        dry_run=True,
    )
