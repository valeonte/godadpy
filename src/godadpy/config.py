from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass
class Config:
    hostname: str
    domain: str
    api_key: str
    api_secret: str
    record_type: str = "A"
    ttl: int = 3600
    max_retries: int = 10
    retry_delay: float = 20.0


def load_config() -> Config:
    load_dotenv()
    required = ("GODADDY_HOSTNAME", "GODADDY_DOMAIN", "GODADDY_API_KEY", "GODADDY_API_SECRET")
    missing = [k for k in required if not os.environ.get(k)]
    if missing:
        raise RuntimeError(f"Missing required environment variables: {', '.join(missing)}")
    return Config(
        hostname=os.environ["GODADDY_HOSTNAME"],
        domain=os.environ["GODADDY_DOMAIN"],
        api_key=os.environ["GODADDY_API_KEY"],
        api_secret=os.environ["GODADDY_API_SECRET"],
        record_type=os.environ.get("GODADDY_RECORD_TYPE", "A"),
        ttl=int(os.environ.get("GODADDY_TTL", "3600")),
        max_retries=int(os.environ.get("GODADDY_MAX_RETRIES", "10")),
        retry_delay=float(os.environ.get("GODADDY_RETRY_DELAY", "20.0")),
    )
