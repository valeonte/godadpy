from __future__ import annotations

import logging
import time

import requests

logger = logging.getLogger(__name__)

_GODADDY_BASE = "https://api.godaddy.com/v1/domains"
_IPIFY_URL = "https://api.ipify.org/?format=json"
_TIMEOUT = 30


class GoDaddyClient:
    def __init__(
        self,
        api_key: str,
        api_secret: str,
        max_retries: int = 10,
        retry_delay: float = 20.0,
    ) -> None:
        self._max_retries = max_retries
        self._retry_delay = retry_delay
        self._session = requests.Session()
        self._session.headers.update(
            {"Authorization": f"sso-key {api_key}:{api_secret}"}
        )

    def get_public_ip(self) -> str:
        resp = self._request_with_retries("GET", _IPIFY_URL)
        return resp.json()["ip"]

    def get_registered_ip(self, domain: str, hostname: str, record_type: str = "A") -> str:
        url = f"{_GODADDY_BASE}/{domain}/records/{record_type}/{hostname}"
        resp = self._request_with_retries("GET", url)
        records: list[dict] = resp.json()
        if len(records) != 1:
            raise RuntimeError(
                f"Expected exactly 1 DNS record for {hostname}.{domain}, got {len(records)}"
            )
        return records[0]["data"]

    def update_record(
        self,
        domain: str,
        hostname: str,
        ip: str,
        ttl: int = 3600,
        record_type: str = "A",
    ) -> None:
        url = f"{_GODADDY_BASE}/{domain}/records/{record_type}/{hostname}"
        self._request_with_retries("PUT", url, json=[{"data": ip, "ttl": ttl}])

    def _request_with_retries(self, method: str, url: str, **kwargs) -> requests.Response:
        last_exc: Exception | None = None
        for attempt in range(1, self._max_retries + 1):
            try:
                resp = self._session.request(method, url, timeout=_TIMEOUT, **kwargs)
                resp.raise_for_status()
                return resp
            except Exception as exc:
                last_exc = exc
                logger.warning(
                    "Attempt %d/%d failed for %s %s: %s",
                    attempt, self._max_retries, method, url, exc,
                )
                if attempt < self._max_retries:
                    time.sleep(self._retry_delay)
        raise RuntimeError(
            f"Maximum retries ({self._max_retries}) reached for {method} {url}"
        ) from last_exc
