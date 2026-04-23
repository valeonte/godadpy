from __future__ import annotations

import pytest
import responses as rsps

from godadpy.client import _GODADDY_BASE, _IPIFY_URL, GoDaddyClient


@pytest.fixture
def client() -> GoDaddyClient:
    return GoDaddyClient("test-key", "test-secret", max_retries=2, retry_delay=0)


@rsps.activate
def test_get_public_ip(client: GoDaddyClient) -> None:
    rsps.add(rsps.GET, _IPIFY_URL, json={"ip": "1.2.3.4"})
    assert client.get_public_ip() == "1.2.3.4"


@rsps.activate
def test_get_registered_ip(client: GoDaddyClient) -> None:
    url = f"{_GODADDY_BASE}/example.com/records/A/home"
    rsps.add(rsps.GET, url, json=[{"data": "5.6.7.8", "ttl": 3600}])
    assert client.get_registered_ip("example.com", "home") == "5.6.7.8"


@rsps.activate
def test_get_registered_ip_wrong_count_raises(client: GoDaddyClient) -> None:
    url = f"{_GODADDY_BASE}/example.com/records/A/home"
    rsps.add(rsps.GET, url, json=[])
    with pytest.raises(RuntimeError, match="Expected exactly 1 DNS record"):
        client.get_registered_ip("example.com", "home")


@rsps.activate
def test_update_record_sends_correct_payload(client: GoDaddyClient) -> None:
    url = f"{_GODADDY_BASE}/example.com/records/A/home"
    rsps.add(rsps.PUT, url, status=200)
    client.update_record("example.com", "home", "9.10.11.12", ttl=600)
    assert rsps.calls[0].request.method == "PUT"
    import json
    raw_body = rsps.calls[0].request.body
    assert raw_body is not None
    body = json.loads(raw_body)
    assert body == [{"data": "9.10.11.12", "ttl": 600}]


@rsps.activate
def test_request_retries_on_failure(client: GoDaddyClient) -> None:
    rsps.add(rsps.GET, _IPIFY_URL, status=500)
    rsps.add(rsps.GET, _IPIFY_URL, json={"ip": "1.2.3.4"})
    assert client.get_public_ip() == "1.2.3.4"
    assert len(rsps.calls) == 2


@rsps.activate
def test_request_raises_after_max_retries(client: GoDaddyClient) -> None:
    rsps.add(rsps.GET, _IPIFY_URL, status=500)
    rsps.add(rsps.GET, _IPIFY_URL, status=500)
    with pytest.raises(RuntimeError, match="Maximum retries"):
        client.get_public_ip()


@rsps.activate
def test_auth_header_is_set(client: GoDaddyClient) -> None:
    rsps.add(rsps.GET, _IPIFY_URL, json={"ip": "1.2.3.4"})
    client.get_public_ip()
    headers = rsps.calls[0].request.headers
    assert headers is not None
    assert headers["Authorization"] == "sso-key test-key:test-secret"
