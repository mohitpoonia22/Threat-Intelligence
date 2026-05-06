from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite:///./threat_intel.db"
    virustotal_api_key: str = ""
    abuseipdb_api_key: str = ""
    otx_api_key: str = ""
    fetch_interval_minutes: int = 30

    class Config:
        env_file = ".env"


settings = Settings()
