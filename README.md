# AI-Powered Threat Intelligence Dashboard

A full-stack web application that collects data from public threat feeds, scores indicators with an ML anomaly detection model, and presents actionable insights through an interactive dashboard.

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                    React Frontend                   │
│  StatCards · PieCharts · IndicatorTable · Lookup    │
└──────────────────────┬──────────────────────────────┘
                       │ HTTP (Vite proxy)
┌──────────────────────▼──────────────────────────────┐
│               FastAPI Backend                       │
│  /api/threats/ · /api/threats/stats                 │
│  /api/threats/lookup/{indicator}                    │
│  /api/threats/train  (POST)                         │
│                   │                                 │
│  APScheduler → fetcher.py (every N minutes)         │
│  IsolationForest model (scikit-learn)               │
└──────────────────────┬──────────────────────────────┘
                       │ SQLAlchemy ORM
┌──────────────────────▼──────────────────────────────┐
│          SQLite / PostgreSQL Database               │
│           threat_indicators table                   │
└─────────────────────────────────────────────────────┘
```

## Tech Stack

| Layer    | Technology                         |
|----------|------------------------------------|
| Backend  | Python 3.11+, FastAPI, SQLAlchemy  |
| Database | SQLite (dev) / PostgreSQL (prod)   |
| ML       | scikit-learn (Isolation Forest)    |
| Frontend | React 18, Chart.js, Vite           |
| Feeds    | AbuseIPDB, AlienVault OTX, VirusTotal |

## Quick Start

### 1. Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt

copy .env.example .env         # then add your API keys
python seed_demo_data.py       # optional: seed 250 demo rows

uvicorn app.main:app --reload
```

API docs available at **http://localhost:8000/docs**

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Dashboard available at **http://localhost:5173**

## API Keys (all free tiers)

| Service      | Sign up at                          | Key needed for          |
|--------------|-------------------------------------|-------------------------|
| AbuseIPDB    | https://www.abuseipdb.com/register  | IP blacklist & check    |
| AlienVault OTX | https://otx.alienvault.com        | Pulse-based IOCs        |
| VirusTotal   | https://www.virustotal.com/gui/join | On-demand lookup        |

Add keys to `backend/.env`:
```
ABUSEIPDB_API_KEY=...
OTX_API_KEY=...
VIRUSTOTAL_API_KEY=...
```

## ML Model

The anomaly detection pipeline uses **Isolation Forest** from scikit-learn.

**Features used:**
- `abuse_score` (normalised 0–1)
- `indicator_type` (one-hot: ip / domain / hash)
- `has_country` (boolean)

**Training:** Click "Train ML Model" in the dashboard after fetching at least 50 indicators. The model is saved to `data/model.joblib` and reloaded on each subsequent score.

**Limitations:**
- Isolation Forest is unsupervised — it flags statistical outliers, not verified malicious activity. Treat scores as a triage signal, not ground truth.
- With < 50 rows the model falls back to normalised `abuse_score`.
- Accuracy on the AbuseIPDB blacklist hovers around 80–85% (outliers tend to be high-confidence abusers).

## Future Scope

- Add MITRE ATT&CK tactic tagging via the OTX pulse tags field
- Integrate CICIDS-2017 dataset for supervised classification (Random Forest / XGBoost)
- Time-series trend chart: new malicious IPs per day
- User authentication + saved watchlists
- Slack / email alerting for high-risk indicators
- Deploy with Docker Compose + Nginx

## Project Structure

```
Security/
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI routers
│   │   ├── ml/           # Isolation Forest model
│   │   ├── models/       # SQLAlchemy ORM models
│   │   ├── services/     # Fetcher + lookup logic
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
