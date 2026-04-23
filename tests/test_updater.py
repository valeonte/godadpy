from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from godadpy.config import Config
from godadpy.updater import run


@pytest.fixture
def config() -> Config:
    return Config(
        hostname="home",
        domain="example.com",
        api_key="key",
        api_secret="secret",
        ttl=3600,
        max_retries=2,
        retry_delay=0,
    )


@patch("godadpy.updater.GoDaddyClient")
def test_no_update_when_ip_unchanged(MockClient: MagicMock, config: Config) -> None:
    client = MockClient.return_value
    client.get_public_ip.return_value = "1.2.3.4"
    client.get_registered_ip.return_value = "1.2.3.4"

    run(config)

    client.update_record.assert_not_called()


@patch("godadpy.updater.GoDaddyClient")
def test_updates_when_ip_changed(MockClient: MagicMock, config: Config) -> None:
    client = MockClient.return_value
    client.get_public_ip.return_value = "9.9.9.9"
    client.get_registered_ip.side_effect = ["1.2.3.4", "9.9.9.9"]

    run(config)

    client.update_record.assert_called_once_with(
        "example.com", "home", "9.9.9.9", 3600, "A"
    )


@patch("godadpy.updater.GoDaddyClient")
def test_verifies_update_after_put(MockClient: MagicMock, config: Config) -> None:
    client = MockClient.return_value
    client.get_public_ip.return_value = "9.9.9.9"
    # First call returns old IP, second (verification) returns new IP
    client.get_registered_ip.side_effect = ["1.2.3.4", "9.9.9.9"]

    run(config)

    assert client.get_registered_ip.call_count == 2


@patch("godadpy.updater.GoDaddyClient")
def test_raises_when_verification_fails(MockClient: MagicMock, config: Config) -> None:
    client = MockClient.return_value
    client.get_public_ip.return_value = "9.9.9.9"
    # Verification returns wrong IP (simulates API lag / failure)
    client.get_registered_ip.side_effect = ["1.2.3.4", "1.2.3.4"]

    with pytest.raises(RuntimeError, match="Update verification failed"):
        run(config)


@patch("godadpy.updater.GoDaddyClient")
def test_client_created_with_config_values(MockClient: MagicMock, config: Config) -> None:
    client = MockClient.return_value
    client.get_public_ip.return_value = "1.2.3.4"
    client.get_registered_ip.return_value = "1.2.3.4"

    run(config)

    MockClient.assert_called_once_with("key", "secret", max_retries=2, retry_delay=0)
