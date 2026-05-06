"""Anomaly / risk scoring model using Isolation Forest + a simple rule layer."""
import logging
import os

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sqlalchemy.orm import Session

from app.models.threat import ThreatIndicator

logger = logging.getLogger(__name__)

MODEL_PATH = "data/model.joblib"
SCALER_PATH = "data/scaler.joblib"


def _extract_features(df: pd.DataFrame) -> pd.DataFrame:
    """Convert raw DB rows into numeric feature matrix."""
    features = pd.DataFrame()
    features["abuse_score"] = df["abuse_score"].fillna(0) / 100.0
    features["is_ip"] = (df["indicator_type"] == "ip").astype(float)
    features["is_domain"] = (df["indicator_type"] == "domain").astype(float)
    features["is_hash"] = (df["indicator_type"] == "hash").astype(float)
    # crude country risk proxy — non-null country gets slight weight
    features["has_country"] = df["country"].notna().astype(float)
    return features


def train(db: Session):
    rows = db.query(ThreatIndicator).all()
    if len(rows) < 50:
        logger.warning("Not enough data to train (%d rows). Need at least 50.", len(rows))
        return

    df = pd.DataFrame([{
        "abuse_score": r.abuse_score,
        "indicator_type": r.indicator_type,
        "country": r.country,
    } for r in rows])

    X = _extract_features(df).values
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    model = IsolationForest(n_estimators=100, contamination=0.1, random_state=42)
    model.fit(X_scaled)

    os.makedirs("data", exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)
    logger.info("Model trained on %d samples and saved.", len(rows))


def score(indicator: ThreatIndicator) -> float:
    """Return a risk score in [0, 1]. Higher = more suspicious."""
    if not os.path.exists(MODEL_PATH) or not os.path.exists(SCALER_PATH):
        # fall back to normalised abuse_score until model is trained
        return min(indicator.abuse_score / 100.0, 1.0)

    model: IsolationForest = joblib.load(MODEL_PATH)
    scaler: StandardScaler = joblib.load(SCALER_PATH)

    df = pd.DataFrame([{
        "abuse_score": indicator.abuse_score,
        "indicator_type": indicator.indicator_type,
        "country": indicator.country,
    }])
    X = _extract_features(df).values
    X_scaled = scaler.transform(X)

    # IsolationForest score_samples returns negative values; map to [0,1]
    raw = model.score_samples(X_scaled)[0]  # typically in [-0.6, 0.1]
    normalised = 1.0 - (raw - (-0.6)) / (0.1 - (-0.6))
    return float(np.clip(normalised, 0.0, 1.0))


def score_bulk(db: Session):
    """Recompute and persist risk scores for every row in the DB."""
    rows = db.query(ThreatIndicator).all()
    for row in rows:
        row.risk_score = score(row)
    db.commit()
    logger.info("Rescored %d indicators.", len(rows))
