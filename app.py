"""
app.py
------
Streamlit web interface for the AI Report Automation system.

Run with:
    streamlit run app.py
"""

import os
import sys
import time
import tempfile
from io import BytesIO

import streamlit as st
import pandas as pd

# Ensure src/ is importable
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from src.data_loader  import load_and_clean, clean_data
from src.analyzer     import calculate_kpis
from src.charts       import generate_all_charts
from src.ai_summary   import generate_ai_summary
from src.pdf_report   import generate_pdf
from src.email_sender import send_report_email

# ── Page Configuration ─────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Report Automation",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  /* Main background */
  .stApp { background: #1E1E2E; color: #E0E0E0; }

  /* Sidebar */
  [data-testid="stSidebar"] { background: #16162A; }

  /* Cards */
  .metric-card {
    background: #2D2D44;
    border: 1px solid #3A3A5C;
    border-radius: 12px;
    padding: 18px 20px;
    text-align: center;
    box-shadow: 0 4px 12px rgba(0,0,0,0.3);
    transition: transform 0.2s ease;
  }
  .metric-card:hover { transform: translateY(-3px); }
  .metric-label { color: #9B9BC0; font-size: 13px; margin-bottom: 6px; }
  .metric-value { color: #6C63FF; font-size: 24px; font-weight: 700; }
  .metric-sub   { color: #43D9AD; font-size: 12px; margin-top: 4px; }

  /* Section headers */
  .section-title {
    color: #6C63FF; font-size: 20px; font-weight: 700;
    border-bottom: 2px solid #3A3A5C; padding-bottom: 8px;
    margin: 24px 0 16px;
  }

  /* Buttons */
  .stButton > button {
    background: linear-gradient(135deg, #6C63FF, #FF6584) !important;
    color: white !important; border: none !important;
    border-radius: 8px !important; font-weight: 600 !important;
    padding: 10px 24px !important; width: 100% !important;
    transition: opacity 0.2s !important;
  }
  .stButton > button:hover { opacity: 0.88 !important; }

  /* DataFrames */
  .stDataFrame { border-radius: 10px; overflow: hidden; }

  /* AI Insights box */
  .insight-box {
    background: #2D2D44;
    border-left: 4px solid #FF6584;
    border-radius: 0 8px 8px 0;
    padding: 16px 20px;
    font-size: 14px;
    line-height: 1.7;
    white-space: pre-wrap;
  }
</style>
""", unsafe_allow_html=True)


# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📊 AI Report Automation")
    st.markdown("---")

    st.markdown("### ⚙️ Settings")
    company = st.text_input("Company Name", value="Acme Corp")
    gemini_key = st.text_input("Gemini API Key (optional)",
                               type="password",
                               placeholder="AIza...")

    st.markdown("---")
    st.markdown("### 📧 Email Settings")
    sender_email    = st.text_input("Sender Email",    placeholder="you@gmail.com")
    sender_password = st.text_input("App Password",    type="password", placeholder="Gmail App Password")
    receiver_email  = st.text_input("Receiver Email",  placeholder="manager@gmail.com")

    st.markdown("---")
    st.markdown(
        "<small style='color:#888;'>AI Report Automation v1.0<br>"
        "Powered by Gemini + ReportLab</small>",
        unsafe_allow_html=True,
    )


# ── Main Area ──────────────────────────────────────────────────────────────────
st.markdown("# 📊 AI Sales Report Automation")
st.markdown("Upload your sales data, generate AI-powered insights, and send the PDF report — all in one click.")
st.markdown("---")

# ── File Upload ────────────────────────────────────────────────────────────────
st.markdown('<div class="section-title">📁 Upload Sales File</div>', unsafe_allow_html=True)

col_up1, col_up2 = st.columns([2, 1])
with col_up1:
    uploaded_file = st.file_uploader(
        "Upload CSV or Excel file",
        type=["csv", "xlsx", "xls"],
        help="The file should have columns: Date, Product, Sales, Quantity",
    )
with col_up2:
    use_demo = st.checkbox("Use demo data (sales.csv)", value=True)
    if use_demo:
        st.info("ℹ️ Demo dataset will be used if no file is uploaded.")


# ── State ──────────────────────────────────────────────────────────────────────
if "results" not in st.session_state:
    st.session_state["results"] = None


# ── Generate Button ────────────────────────────────────────────────────────────
if st.button("🚀 Generate Report", key="gen_btn"):
    with st.spinner("Running pipeline…"):

        # Determine data source
        base = os.path.dirname(os.path.abspath(__file__))
        tmp_dir     = tempfile.mkdtemp()
        charts_dir  = os.path.join(base, "charts")
        reports_dir = os.path.join(base, "reports")

        if uploaded_file is not None:
            suffix = ".xlsx" if uploaded_file.name.endswith(("xlsx", "xls")) else ".csv"
            tmp_path = os.path.join(tmp_dir, f"upload{suffix}")
            with open(tmp_path, "wb") as f:
                f.write(uploaded_file.read())
            data_path = tmp_path
        else:
            data_path = os.path.join(base, "data", "sales.csv")

        # Set Gemini key if provided via UI
        if gemini_key:
            os.environ["GEMINI_API_KEY"] = gemini_key

        try:
            # Pipeline steps with progress bar
            progress = st.progress(0, text="Loading data…")
            df   = load_and_clean(data_path)
            progress.progress(20, text="Analysing KPIs…")
            kpis = calculate_kpis(df)
            progress.progress(40, text="Generating charts…")
            chart_paths = generate_all_charts(kpis, charts_dir)
            progress.progress(60, text="Generating AI insights…")
            ai_text = generate_ai_summary(kpis)
            progress.progress(80, text="Building PDF…")

            import time as _time; ts = _time.strftime("%Y%m%d_%H%M%S")
            pdf_path = generate_pdf(
                kpis, chart_paths, ai_text, reports_dir,
                company=company, filename=f"sales_report_{ts}.pdf",
            )
            progress.progress(100, text="Done!")

            st.session_state["results"] = {
                "df": df, "kpis": kpis, "ai_text": ai_text,
                "chart_paths": chart_paths, "pdf_path": pdf_path,
            }
            st.success("✅ Report generated successfully!")

        except Exception as e:
            st.error(f"❌ Pipeline failed: {e}")


# ── Display Results ────────────────────────────────────────────────────────────
res = st.session_state.get("results")
if res:
    kpis        = res["kpis"]
    chart_paths = res["chart_paths"]
    ai_text     = res["ai_text"]
    pdf_path    = res["pdf_path"]
    df          = res["df"]

    st.markdown("---")

    # KPI Cards
    st.markdown('<div class="section-title">📈 Key Performance Indicators</div>', unsafe_allow_html=True)
    c1, c2, c3, c4, c5 = st.columns(5)
    cards = [
        (c1, "Total Revenue",    f"₹{kpis['total_sales']:,.0f}",   ""),
        (c2, "Avg Revenue",      f"₹{kpis['average_sales']:,.0f}", "per record"),
        (c3, "Units Sold",       f"{kpis['total_quantity']:,}",     "total"),
        (c4, "Best Product",     kpis["best_product"],              "by revenue"),
        (c5, "Days Analysed",    str(kpis["num_days"]),             f"{kpis['num_products']} products"),
    ]
    for col, label, value, sub in cards:
        with col:
            st.markdown(
                f'<div class="metric-card">'
                f'<div class="metric-label">{label}</div>'
                f'<div class="metric-value">{value}</div>'
                f'<div class="metric-sub">{sub}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    # Data preview
    st.markdown('<div class="section-title">📋 Data Preview</div>', unsafe_allow_html=True)
    st.dataframe(df.style.format({"Sales": "₹{:,.0f}", "Quantity": "{:,}"}),
                 width="stretch")

    # Charts
    st.markdown('<div class="section-title">📊 Charts</div>', unsafe_allow_html=True)
    tab1, tab2, tab3 = st.tabs(["📊 Bar Chart", "🥧 Pie Chart", "📈 Line Chart"])
    for tab, key in zip([tab1, tab2, tab3], ["bar", "pie", "line"]):
        with tab:
            path = chart_paths.get(key)
            if path and os.path.exists(path):
                st.image(path, width="stretch")

    # AI Insights
    st.markdown('<div class="section-title">🤖 AI-Generated Insights</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="insight-box">{ai_text}</div>', unsafe_allow_html=True)

    # Download + Email
    st.markdown('<div class="section-title">📥 Download & Email</div>', unsafe_allow_html=True)
    col_dl, col_mail = st.columns(2)

    with col_dl:
        with open(pdf_path, "rb") as f:
            pdf_bytes = f.read()
        st.download_button(
            "⬇️ Download PDF Report",
            data=pdf_bytes,
            file_name=os.path.basename(pdf_path),
            mime="application/pdf",
            key="dl_btn",
        )

    with col_mail:
        if st.button("📧 Send Email Report", key="email_btn"):
            if not sender_email or not sender_password or not receiver_email:
                st.warning("⚠️ Please fill in Email Settings in the sidebar.")
            else:
                with st.spinner("Sending email…"):
                    ok = send_report_email(
                        pdf_path=pdf_path,
                        kpis=kpis,
                        sender_email=sender_email,
                        sender_password=sender_password,
                        receiver_email=receiver_email,
                        company=company,
                    )
                if ok:
                    st.success(f"✅ Email sent to {receiver_email}!")
                else:
                    st.error("❌ Email failed. Check credentials in the sidebar.")

else:
    # Empty state
    st.markdown("""
    <div style="text-align:center; padding:60px 20px; color:#666;">
        <div style="font-size:64px;">📊</div>
        <h3 style="color:#9B9BC0; margin-top:16px;">No report generated yet</h3>
        <p>Upload a sales file or use demo data, then click <b>Generate Report</b>.</p>
    </div>
    """, unsafe_allow_html=True)
