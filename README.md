# 🛡️ Threat Intelligence Platform — AI-Assisted Malicious Indicator Detection

A full-stack **cyber threat intelligence (CTI)** platform that ingests Indicators of Compromise (IOCs) from public threat feeds, applies machine-learning-based anomaly detection to triage them, and surfaces actionable intelligence to analysts through an interactive SOC-style dashboard.

The goal of this project is to mirror a lightweight version of what a Security Operations Center (SOC) or Threat Intel team does day-to-day: **collect → correlate → score → triage** malicious IPs, domains, and file hashes — with ML used as a force multiplier for detection, not a replacement for it.

---

## 🎯 Security Capabilities

- **Multi-source IOC aggregation** — pulls indicators (IPs, domains, hashes) from live OSINT threat feeds (AbuseIPDB, AlienVault OTX, VirusTotal)
- **On-demand indicator enrichment** — look up any IP/domain/hash and get real-time reputation and context
- **Anomaly-based threat scoring** — an unsupervised ML model flags statistically anomalous indicators for analyst review, reducing manual triage time
- **Analyst dashboard** — stat cards, distribution charts, and a searchable indicator table designed for quick threat triage
- **Scheduled feed collection** — automated polling keeps the indicator database current without manual intervention

---

## 🏗️ Security Architecture

```
┌─────────────────────────────────────────────────────┐
│              Analyst-Facing Dashboard (React)        │
│   Threat Stats · Indicator Distribution · IOC Lookup │
│         (SOC-style triage & investigation UI)        │
└──────────────────────┬────────────────────────────────┘
                       │ HTTPS (Vite proxy)
┌──────────────────────▼────────────────────────────────┐
│            Detection & Correlation API (FastAPI)      │
│  /api/threats/  · /api/threats/stats                  │
│  /api/threats/lookup/{indicator}                      │
│  /api/threats/train  (retrain detection model)        │
│                                                        │
│  Scheduled Collector → fetcher.py (polls threat feeds) │
│  Anomaly Detection Engine (Isolation Forest)           │
└──────────────────────┬────────────────────────────────┘
                       │ SQLAlchemy ORM
┌──────────────────────▼────────────────────────────────┐
│           Threat Indicator Store (SQLite/Postgres)     │
│              threat_indicators table                   │
└──────────────────────────────────────────────────────┘
```

**Defense-in-depth of the pipeline itself:**
1. **Collection layer** — scheduled jobs pull raw IOC data from multiple independent OSINT sources, reducing single-feed blind spots
2. **Correlation & detection layer** — normalizes indicator data and applies anomaly scoring to prioritize what an analyst should look at first
3. **Presentation layer** — read-only analyst dashboard for investigation and lookup; no indicator data is ever executed or actively probed against its source

---

## 🌐 Threat Intelligence Sources

| Feed / Source   | Type of Intelligence                 | Sign up (free tier)                 |
|------------------|---------------------------------------|--------------------------------------|
| AbuseIPDB        | IP reputation & abuse confidence score | https://www.abuseipdb.com/register  |
| AlienVault OTX    | Community-sourced pulses (IOC bundles) | https://otx.alienvault.com          |
| VirusTotal        | Multi-engine file hash / URL reputation | https://www.virustotal.com/gui/join |

Add keys to `backend/.env`:
```
ABUSEIPDB_API_KEY=...
OTX_API_KEY=...
VIRUSTOTAL_API_KEY=...
```

---

## 🧠 Detection Methodology

The anomaly detection engine uses **Isolation Forest** (scikit-learn) — chosen because real-world threat data is heavily imbalanced (most indicators are benign or low-signal), making unsupervised outlier detection more practical than requiring hand-labeled malicious/benign training data.

**Features used for scoring:**
- `abuse_score` (normalised reputation score, 0–1)
- `indicator_type` (one-hot encoded: IP / domain / hash)
- `has_country` (geolocation availability as a weak signal)

**Training:** Triggered from the dashboard ("Train ML Model") once ≥ 50 indicators have been collected. The trained model is persisted to `data/model.joblib` and reused for scoring until retrained.

**Detection limitations (read before treating scores as verdicts):**
- Isolation Forest surfaces **statistical outliers**, not confirmed malicious activity — it's a **triage signal**, not a verdict. All flagged indicators should be reviewed before action is taken.
- Below 50 collected indicators, the system falls back to normalized `abuse_score` alone rather than the ML model, since Isolation Forest needs a minimum population to model "normal" behavior.
- Benchmarked against the AbuseIPDB blacklist, the model's outlier flags align with known-bad indicators ~80–85% of the time — useful for prioritization, not a substitute for verified threat intel.

---

## ⚙️ Tech Stack

| Layer    | Technology                         |
|----------|-------------------------------------|
| Backend  | Python 3.11+, FastAPI, SQLAlchemy   |
| Database | SQLite (dev) / PostgreSQL (prod)    |
| Detection Engine | scikit-learn (Isolation Forest) |
| Frontend | React 18, Chart.js, Vite            |
| Threat Feeds | AbuseIPDB, AlienVault OTX, VirusTotal |

---

## 🚀 Quick Start

### 1. Backend (Detection API)

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt

copy .env.example .env         # then add your threat feed API keys
python seed_demo_data.py       # optional: seed 250 demo indicators

uvicorn app.main:app --reload
```

API docs available at **http://localhost:8000/docs**

### 2. Frontend (Analyst Dashboard)

```bash
cd frontend
npm install
npm run dev
```

Dashboard available at **http://localhost:5173**

---

## 🗺️ Roadmap

- [ ] **MITRE ATT&CK tagging** — map OTX pulse tags to ATT&CK tactics/techniques for richer context
- [ ] **Supervised classification** — integrate the CICIDS-2017 dataset for a Random Forest / XGBoost model alongside the anomaly detector
- [ ] **Threat trend analytics** — time-series view of new malicious indicators per day
- [ ] **Analyst accounts + watchlists** — authentication and saved indicator watchlists
- [ ] **Alerting** — Slack / email notifications for high-confidence threats
- [ ] **Hardened deployment** — Docker Compose + Nginx reverse proxy

---

## 📁 Project Structure

```
Security/
├── backend/
│   ├── app/
│   │   ├── api/          # Detection & lookup API routers
│   │   ├── ml/           # Isolation Forest anomaly detection engine
│   │   ├── models/       # SQLAlchemy ORM models (threat indicators)
│   │   ├── services/     # Feed collector + indicator lookup logic
│   │   ├── config.py
│   │   ├── database.py
│   │   └── main.py
│   ├── seed_demo_data.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/   # StatCard, PieChart, LookupPanel, IndicatorTable
│   │   ├── App.jsx
│   │   └── api.js
│   └── package.json
└── README.md
```

---

## ⚠️ Disclaimer

This project is for educational and portfolio purposes. It performs passive lookups and reputation checks against third-party threat intelligence APIs only — it does not execute, detonate, or actively scan any indicator. Always respect the rate limits and terms of service of the underlying feed providers.
