"""Seed the DB with synthetic data so the dashboard works without real API keys."""
import random
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from app.database import SessionLocal, engine, Base
from app.models.threat import ThreatIndicator

Base.metadata.create_all(bind=engine)

COUNTRIES = ["CN", "RU", "US", "BR", "IN", "DE", "KR", "UA", "IR", "NL"]
ISPS = ["Chinanet", "Rostelecom", "DigitalOcean", "OVH", "Linode", "Hetzner"]
SOURCES = ["abuseipdb", "otx"]

db = SessionLocal()
try:
    if db.query(ThreatIndicator).count() > 0:
        print("DB already has data — skipping seed.")
        sys.exit(0)

    for i in range(200):
        abuse = random.uniform(10, 100)
        db.add(ThreatIndicator(
            indicator=f"192.168.{random.randint(0,255)}.{random.randint(1,254)}",
            indicator_type="ip",
            source=random.choice(SOURCES),
            abuse_score=abuse,
            risk_score=abuse / 100.0,
            country=random.choice(COUNTRIES),
            isp=random.choice(ISPS),
            is_malicious=1 if abuse > 70 else 0,
        ))

    for i in range(50):
        db.add(ThreatIndicator(
            indicator=f"malicious-domain-{i}.xyz",
            indicator_type="domain",
            source="otx",
            abuse_score=random.uniform(50, 100),
            risk_score=random.uniform(0.5, 1.0),
            is_malicious=1,
        ))

    db.commit()
    print(f"Seeded 250 demo indicators.")
finally:
    db.close()
