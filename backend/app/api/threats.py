from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.ml import model as ml_model
from app.models.threat import ThreatIndicator
from app.services.lookup import lookup_abuseipdb, lookup_virustotal

router = APIRouter(prefix="/api/threats", tags=["threats"])


class IndicatorOut(BaseModel):
    id: int
    indicator: str
    indicator_type: str
    source: str
    abuse_score: float
    risk_score: float
    country: Optional[str]
    isp: Optional[str]
    tags: Optional[str]
    is_malicious: int

    class Config:
        from_attributes = True


class StatsOut(BaseModel):
    total: int
    malicious: int
    by_type: dict
    by_source: dict
    top_countries: dict


@router.get("/", response_model=List[IndicatorOut])
def list_indicators(
    indicator_type: Optional[str] = None,
    min_risk: float = 0.0,
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db),
):
    q = db.query(ThreatIndicator).filter(ThreatIndicator.risk_score >= min_risk)
    if indicator_type:
        q = q.filter(ThreatIndicator.indicator_type == indicator_type)
    return q.order_by(ThreatIndicator.risk_score.desc()).limit(limit).all()


@router.get("/stats", response_model=StatsOut)
def get_stats(db: Session = Depends(get_db)):
    rows = db.query(ThreatIndicator).all()
    by_type: dict = {}
    by_source: dict = {}
    by_country: dict = {}
    malicious = 0

    for r in rows:
        by_type[r.indicator_type] = by_type.get(r.indicator_type, 0) + 1
        by_source[r.source] = by_source.get(r.source, 0) + 1
        if r.country:
            by_country[r.country] = by_country.get(r.country, 0) + 1
        if r.is_malicious:
            malicious += 1

    top_countries = dict(sorted(by_country.items(), key=lambda x: x[1], reverse=True)[:10])
    return StatsOut(
        total=len(rows),
        malicious=malicious,
        by_type=by_type,
        by_source=by_source,
        top_countries=top_countries,
    )


@router.get("/lookup/{indicator}")
def lookup_indicator(indicator: str, indicator_type: str = "ip", db: Session = Depends(get_db)):
    """Real-time lookup of an IP/domain/hash across configured sources."""
    results = {}

    if indicator_type == "ip":
        results["abuseipdb"] = lookup_abuseipdb(indicator)

    results["virustotal"] = lookup_virustotal(indicator, indicator_type)

    # compute ML risk score if we have a matching DB entry
    db_entry = db.query(ThreatIndicator).filter_by(indicator=indicator).first()
    if db_entry:
        results["risk_score"] = ml_model.score(db_entry)
    else:
        # synthesise a temporary object for scoring
        tmp = ThreatIndicator(
            indicator=indicator,
            indicator_type=indicator_type,
            source="lookup",
            abuse_score=results.get("abuseipdb", {}).get("abuse_score", 0.0),
            country=results.get("abuseipdb", {}).get("country"),
        )
        results["risk_score"] = ml_model.score(tmp)

    return results


@router.post("/train")
def trigger_training(db: Session = Depends(get_db)):
    ml_model.train(db)
    ml_model.score_bulk(db)
    return {"status": "training complete"}
