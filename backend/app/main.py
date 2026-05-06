import logging

from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.threats import router as threats_router
from app.config import settings
from app.database import SessionLocal, engine
from app.models.threat import ThreatIndicator  # noqa: F401 — registers table
from app.database import Base
from app.services.fetcher import run_all_fetchers

logging.basicConfig(level=logging.INFO)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Threat Intelligence Dashboard API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(threats_router)

scheduler = BackgroundScheduler()


@app.on_event("startup")
def start_scheduler():
    def _fetch_job():
        db = SessionLocal()
        try:
            run_all_fetchers(db)
        finally:
            db.close()

    scheduler.add_job(
        _fetch_job,
        trigger="interval",
        minutes=settings.fetch_interval_minutes,
        id="threat_fetch",
        replace_existing=True,
    )
    scheduler.start()


@app.on_event("shutdown")
def stop_scheduler():
    scheduler.shutdown()


@app.get("/health")
def health():
    return {"status": "ok"}
