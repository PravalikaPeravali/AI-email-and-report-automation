# 📊 AI Email & Report Automation

> A Python application that reads sales data, analyses KPIs, generates charts, 
> writes business insights using Google Gemini AI, creates a PDF report, 
> and emails it — fully automatically.

---

## 🗂️ Folder Structure

```
AI_Report_Automation/
│
├── data/
│      sales.csv            # Sales data (CSV or Excel)
│
├── charts/                 # Auto-generated chart images
│      bar_chart.png
│      pie_chart.png
│      line_chart.png
│
├── reports/                # Generated PDF reports
│      sales_report_*.pdf
│
├── src/
│      data_loader.py       # Load & clean CSV/Excel
│      analyzer.py          # KPI calculations
│      charts.py            # Bar, Pie, Line chart generation
│      ai_summary.py        # Gemini AI insights
│      pdf_report.py        # PDF assembly with ReportLab
│      email_sender.py      # SMTP email with attachment
│      main.py              # Pipeline orchestrator + scheduler
│
├── app.py                  # Streamlit web UI
├── .env.example            # Template — copy to .env
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone / Open the project

```bash
cd D:\AI_Report_Automation
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure credentials

```bash
copy .env.example .env
```

Edit `.env` and fill in:

| Key | Description |
|-----|-------------|
| `GEMINI_API_KEY` | Your Google Gemini API key |
| `SENDER_EMAIL` | Your Gmail address |
| `SENDER_PASSWORD` | Gmail **App Password** (not your login password) |
| `RECEIVER_EMAIL` | Who receives the report |
| `COMPANY_NAME` | Appears in the PDF header |

> **Gmail App Password**: Account → Security → 2-Step Verification → App Passwords

---

## ▶️ Running the Pipeline

### Run once (dry-run, no email sent)

```bash
python src/main.py --dry-run
```

### Run once and send email

```bash
python src/main.py
```

### Schedule daily at 9:00 AM

```bash
python src/main.py --schedule
```

### Use a custom file

```bash
python src/main.py --file path/to/your/data.csv
```

---

## 🌐 Streamlit UI

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

Features:
- 📁 Upload CSV / Excel or use the demo dataset
- 📈 Live KPI cards
- 📊 Bar, Pie, Line charts (tabbed view)
- 🤖 AI-generated insights panel
- ⬇️ Download PDF report
- 📧 Send email from the UI

---

## 📊 Data Format

Your CSV must have at minimum these columns:

| Column | Type | Example |
|--------|------|---------|
| `Date` | Date | `01-01-26` |
| `Product` | String | `Laptop` |
| `Sales` | Number | `50000` |
| `Quantity` | Number | `5` |

---

## 🧠 AI Insights (Gemini)

If `GEMINI_API_KEY` is set, the app calls **Gemini 1.5 Flash** with a structured prompt including:
- Executive Summary
- 5 Key Insights
- 3 Recommendations
- Risk Factors

If the key is missing or invalid, a rule-based static summary is generated automatically.

---

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `pandas` | Data loading & analysis |
| `matplotlib` + `seaborn` | Chart generation |
| `google-generativeai` | Gemini AI integration |
| `reportlab` | PDF generation |
| `schedule` | Daily scheduling |
| `streamlit` | Web UI |
| `python-dotenv` | Environment variable management |
| `openpyxl` | Excel file support |

---

## 🔒 Security Notes

- Never commit your `.env` file — add it to `.gitignore`
- Use Gmail **App Passwords**, not your account password
- The `.env.example` file is safe to commit (it contains no real credentials)

---

## 📄 License

MIT — free to use and modify.
