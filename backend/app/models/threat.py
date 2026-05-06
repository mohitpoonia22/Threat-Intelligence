from datetime import datetime

from sqlalchemy import Column, DateTime, Float, Integer, String, Text

from app.database import Base


class ThreatIndicator(Base):
    __tablename__ = "threat_indicators"

    id = Column(Integer, primary_key=True, index=True)
    indicator = Column(String, index=True, nullable=False)   # IP, domain, or hash
    indicator_type = Column(String, nullable=False)           # "ip", "domain", "hash"
    source = Column(String, nullable=False)                   # "abuseipdb", "otx", "virustotal"
    abuse_score = Column(Float, default=0.0)                  # raw score from source (0-100)
    risk_score = Column(Float, default=0.0)                   # ML-computed risk score (0-1)
    country = Column(String, nullable=True)
    isp = Column(String, nullable=True)
    tags = Column(Text, nullable=True)                        # JSON list of threat categories
    raw_data = Column(Text, nullable=True)                    # full JSON response stored as text
    is_malicious = Column(Integer, default=0)                 # 1 = malicious, 0 = benign
    first_seen = Column(DateTime, default=datetime.utcnow)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
