import os
from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv("AOB_DATABASE_URL", "sqlite:///./assetopsbench.db")
    api_key: str | None = os.getenv("AOB_API_KEY")
    max_payload_bytes: int = int(os.getenv("AOB_MAX_PAYLOAD_BYTES", "2000000"))
    evidence_max_age_seconds: float = float(os.getenv("AOB_EVIDENCE_MAX_AGE_SECONDS", "2.0"))
    require_two_independent_modalities: bool = os.getenv("AOB_REQUIRE_TWO_MODALITIES", "true").lower() == "true"

settings = Settings()
