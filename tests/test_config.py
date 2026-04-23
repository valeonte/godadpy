from __future__ import annotations

from collections.abc import Generator
from unittest.mock import patch

import pytest

from godadpy.config import load_config


@pytest.fixture(autouse=True)
def no_dotenv() -> Generator[None, None, None]:
    with patch("godadpy.config.load_dotenv"):
        yield


def test_load_config_raises_when_vars_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in ("GODADDY_HOSTNAME", "GODADDY_DOMAIN", "GODADDY_API_KEY", "GODADDY_API_SECRET"):
        monkeypatch.delenv(key, raising=False)
    with pytest.raises(RuntimeError, match="Missing required environment variables"):
        load_config()


def test_load_config_reads_env_vars(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GODADDY_HOSTNAME", "home")
    monkeypatch.setenv("GODADDY_DOMAIN", "example.com")
    monkeypatch.setenv("GODADDY_API_KEY", "mykey")
    monkeypatch.setenv("GODADDY_API_SECRET", "mysecret")

    config = load_config()

    assert config.hostname == "home"
    assert config.domain == "example.com"
    assert config.api_key == "mykey"
    assert config.api_secret == "mysecret"
    assert config.ttl == 3600
    assert config.record_type == "A"


def test_load_config_optional_overrides(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GODADDY_HOSTNAME", "home")
    monkeypatch.setenv("GODADDY_DOMAIN", "example.com")
    monkeypatch.setenv("GODADDY_API_KEY", "k")
    monkeypatch.setenv("GODADDY_API_SECRET", "s")
    monkeypatch.setenv("GODADDY_TTL", "600")
    monkeypatch.setenv("GODADDY_MAX_RETRIES", "3")
    monkeypatch.setenv("GODADDY_RETRY_DELAY", "5.0")
    monkeypatch.setenv("GODADDY_RECORD_TYPE", "AAAA")

    config = load_config()

    assert config.ttl == 600
    assert config.max_retries == 3
    assert config.retry_delay == 5.0
    assert config.record_type == "AAAA"
