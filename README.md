# CAPA / QMS Tracker

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35-red?logo=streamlit)
![SQLite](https://img.shields.io/badge/Database-SQLite-green?logo=sqlite)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow)
![ISO 13485](https://img.shields.io/badge/Process-ISO%2013485-orange)
![IEC 62304](https://img.shields.io/badge/Software-IEC%2062304-blue)
![Tests](https://github.com/costanzapistone/capa-qms-tracker/actions/workflows/ci.yml/badge.svg)

> A lightweight, **ISO 13485–compliant** Corrective and Preventive Action (CAPA) management web application built with Python, Streamlit, and SQLite.

---

## 🔗 Live Demo

> **[▶ Launch App](https://your-app-name.streamlit.app)** ← *(link added after deployment)*

---

## 🎯 Purpose

This tool demonstrates a complete, closed-loop CAPA management workflow as required by:

- **ISO 13485:2016** — Medical devices quality management systems (§8.5.2 Corrective Action, §8.5.3 Preventive Action)
- **FDA 21 CFR Part 820** — Quality System Regulation (§820.100 CAPA)
- **ISO 14971:2019** — Risk management principles (RPN-based prioritization)
- **IEC 62304:2006+AMD1** — Software lifecycle process (documentation structure)

---

## ✨ Key Features

| Feature | Description |
|---|---|
| 📋 **CAPA Logging** | Record nonconformances with full traceability |
| 🔢 **RPN Scoring** | Automatic Risk Priority Number = Severity × Occurrence × Detection |
| 🔄 **Status Workflow** | Open → In Progress → Pending Verification → Closed |
| 📊 **Dashboard KPIs** | Open CAPAs, overdue count, average RPN, trend charts |
| 🗺️ **Risk Matrix** | Interactive 5×5 heatmap (ISO 14971 style) |
| 📝 **Audit Trail** | Tamper-evident log of every field change |
| 👥 **Role-Based Access** | Initiator / QM Reviewer / Approver |
| 📤 **Export** | CSV and PDF report generation |

---

## 🗂️ Project Structure

```
capa-qms-tracker/
├── app/
│   ├── main.py                  # Streamlit entry point
│   ├── auth.py                  # Authentication logic
│   ├── database.py              # SQLAlchemy models & DB init
│   ├── capa_manager.py          # Core CAPA CRUD operations
│   ├── risk_calculator.py       # RPN = S × O × D logic
│   └── pages/
│       ├── 01_Dashboard.py      # Overview metrics & charts
│       ├── 02_New_CAPA.py       # Create new CAPA request
│       ├── 03_CAPA_Detail.py    # View/edit individual CAPA
│       ├── 04_Risk_Matrix.py    # Risk priority heat map
│       └── 05_Reports.py        # Export / audit reports
│
├── docs/
│   ├── SRS.md                   # Software Requirements Specification
│   ├── SDD.md                   # Software Design Document
│   ├── ITP.md                   # Installation & Test Plan
│   ├── SOP_CAPA.md              # Standard Operating Procedure
│   └── CHANGELOG.md             # Version history
│
├── tests/
│   ├── test_database.py
│   ├── test_risk_calculator.py
│   └── test_capa_manager.py
│
├── data/                        # SQLite DB (gitignored)
├── .github/workflows/ci.yml     # GitHub Actions CI
├── .streamlit/config.toml       # UI theme
├── requirements.txt
└── README.md
```

---

## 🚀 Local Setup

```bash
# 1. Clone the repository
git clone https://github.com/costanzapistone/capa-qms-tracker.git
cd capa-qms-tracker

# 2. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate          # macOS / Linux
# venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
streamlit run app/main.py
```

---

## 📐 Technology Stack

| Layer | Technology | Reason |
|---|---|---|
| UI Framework | Streamlit 1.35 | Rapid, Python-native dashboards |
| Language | Python 3.11+ | Industry standard |
| Database | SQLite + SQLAlchemy | Lightweight, zero-config |
| Visualization | Plotly | Interactive charts |
| Authentication | streamlit-authenticator | Role-based login |
| Testing | pytest + pytest-cov | Automated verification |
| CI/CD | GitHub Actions | Continuous integration |
| Deployment | Streamlit Community Cloud | Free, public, shareable |

---

## 📚 Documentation

All documents follow IEC 62304 software lifecycle structure:

| Document | Description |
|---|---|
| [SRS.md](docs/SRS.md) | Software Requirements Specification |
| [SDD.md](docs/SDD.md) | Software Design Document |
| [SOP_CAPA.md](docs/SOP_CAPA.md) | Standard Operating Procedure |
| [ITP.md](docs/ITP.md) | Installation & Test Plan |
| [CHANGELOG.md](docs/CHANGELOG.md) | Version history |

---

## 🧪 Running Tests

```bash
pytest tests/ -v --cov=app --cov-report=term-missing
```

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 👤 Author

**Costanza Pistone**
Built as a portfolio project demonstrating ISO 13485 CAPA management competency for Quality Management roles in the medical device / surgical robotics industry.

---

*This project is for portfolio/educational purposes. Not intended for use in regulated production environments without formal validation.*
