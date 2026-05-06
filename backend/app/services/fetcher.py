"""Pulls threat indicators from AbuseIPDB and AlienVault OTX."""
import json
import logging
from datetime import datetime

import httpx
from sqlalchemy.orm import Session

from app.config import settings
from app.models.threat import ThreatIndicator

logger = logging.getLogger(__name__)

ABUSEIPDB_BLACKLIST_URL = "https://api.abuseipdb.com/api/v2/blacklist"
OTX_PULSE_URL = "https://otx.alienvault.com/api/v1/pulses/subscribed"


def _upsert_indicator(db: Session, indicator: str, indicator_type: str, source: str, **kwargs):
    existing = db.query(ThreatIndicator).filter_by(indicator=indicator, source=source).first()
    if existing:
        for k, v in kwargs.items():
            setattr(existing, k, v)
        existing.last_updated = datetime.utcnow()
    else:
        db.add(ThreatIndicator(
            indicator=indicator,
            indicator_type=indicator_type,
            source=source,
            **kwargs,
        ))
    db.commit()


def fetch_abuseipdb(db: Session, limit: int = 500):
    if not settings.abuseipdb_api_key:
        logger.warning("AbuseIPDB key not set — skipping fetch.")
        return

    headers = {"Key": settings.abuseipdb_api_key, "Accept": "application/json"}
    params = {"confidenceMinimum": 90, "limit": limit}

    try:
        with httpx.Client(timeout=30) as client:
            resp = client.get(ABUSEIPDB_BLACKLIST_URL, headers=headers, params=params)
            resp.raise_for_status()
            data = resp.json().get("data", [])

        for entry in data:
            _upsert_indicator(
                db,
                indicator=entry["ipAddress"],
                indicator_type="ip",
                source="abuseipdb",
                abuse_score=float(entry.get("abuseConfidenceScore", 0)),
                country=entry.get("countryCode"),
                isp=entry.get("isp"),
                raw_data=json.dumps(entry),
                is_malicious=1,
            )
        logger.info("AbuseIPDB: fetched %d indicators.", len(data))
    except httpx.HTTPError as exc:
        logger.error("AbuseIPDB fetch failed: %s", exc)


def fetch_otx_pulses(db: Session):
    if not settings.otx_api_key:
        logger.warning("OTX key not set — skipping fetch.")
        return

    headers = {"X-OTX-API-KEY": settings.otx_api_key}
    try:
        with httpx.Client(timeout=30) as client:
            resp = client.get(OTX_PULSE_URL, headers=headers, params={"limit": 10})
            resp.raise_for_status()
            pulses = resp.json().get("results", [])

        count = 0
        for pulse in pulses:
            tags = json.dumps(pulse.get("tags", []))
            for ioc in pulse.get("indicators", []):
                itype_raw = ioc.get("type", "")
                if itype_raw in ("IPv4", "IPv6"):
                    itype = "ip"
                elif itype_raw in ("domain", "hostname", "URL"):
                    itype = "domain"
                elif itype_raw in ("FileHash-MD5", "FileHash-SHA256"):
                    itype = "hash"
                else:
                    continue

                _upsert_indicator(
                    db,
                    indicator=ioc["indicator"],
                    indicator_type=itype,
                    source="otx",
                    tags=tags,
                    raw_data=json.dumps(ioc),
                    is_malicious=1,
                )
                count += 1
        logger.info("OTX: fetched %d indicators from %d pulses.", count, len(pulses))
    except httpx.HTTPError as exc:
        logger.error("OTX fetch failed: %s", exc)


def run_all_fetchers(db: Session):
    logger.info("Running scheduled threat feed fetch…")
    fetch_abuseipdb(db)
    fetch_otx_pulses(db)
    logger.info("Fetch complete.")
