"""On-demand indicator lookup via VirusTotal and AbuseIPDB."""
import json
import logging

import httpx

from app.config import settings

logger = logging.getLogger(__name__)


def lookup_virustotal(indicator: str, indicator_type: str) -> dict:
    if not settings.virustotal_api_key:
        return {"error": "VirusTotal API key not configured."}

    type_map = {"ip": "ip_addresses", "domain": "domains", "hash": "files"}
    vt_type = type_map.get(indicator_type)
    if not vt_type:
        return {"error": f"Unsupported indicator type: {indicator_type}"}

    url = f"https://www.virustotal.com/api/v3/{vt_type}/{indicator}"
    headers = {"x-apikey": settings.virustotal_api_key}

    try:
        with httpx.Client(timeout=15) as client:
            resp = client.get(url, headers=headers)
            resp.raise_for_status()
            data = resp.json()

        stats = data.get("data", {}).get("attributes", {}).get("last_analysis_stats", {})
        return {
            "indicator": indicator,
            "type": indicator_type,
            "source": "virustotal",
            "malicious": stats.get("malicious", 0),
            "suspicious": stats.get("suspicious", 0),
            "harmless": stats.get("harmless", 0),
            "undetected": stats.get("undetected", 0),
            "raw": data,
        }
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 404:
            return {"indicator": indicator, "source": "virustotal", "error": "Not found in VirusTotal."}
        return {"error": str(exc)}
    except httpx.HTTPError as exc:
        return {"error": str(exc)}


def lookup_abuseipdb(ip: str) -> dict:
    if not settings.abuseipdb_api_key:
        return {"error": "AbuseIPDB API key not configured."}

    headers = {"Key": settings.abuseipdb_api_key, "Accept": "application/json"}
    params = {"ipAddress": ip, "maxAgeInDays": 90, "verbose": True}

    try:
        with httpx.Client(timeout=15) as client:
            resp = client.get("https://api.abuseipdb.com/api/v2/check", headers=headers, params=params)
            resp.raise_for_status()
            data = resp.json().get("data", {})

        return {
            "indicator": ip,
            "type": "ip",
            "source": "abuseipdb",
            "abuse_score": data.get("abuseConfidenceScore", 0),
            "country": data.get("countryCode"),
            "isp": data.get("isp"),
            "total_reports": data.get("totalReports", 0),
            "is_whitelisted": data.get("isWhitelisted", False),
        }
    except httpx.HTTPError as exc:
        return {"error": str(exc)}
