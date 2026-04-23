from __future__ import annotations

import logging

from godadpy.client import GoDaddyClient
from godadpy.config import Config

logger = logging.getLogger(__name__)


def run(config: Config) -> None:
    client = GoDaddyClient(
        config.api_key,
        config.api_secret,
        max_retries=config.max_retries,
        retry_delay=config.retry_delay,
    )

    current_ip = client.get_public_ip()
    logger.info("Current public IP: %s", current_ip)

    registered_ip = client.get_registered_ip(config.domain, config.hostname, config.record_type)
    logger.info("Registered IP for %s.%s: %s", config.hostname, config.domain, registered_ip)

    if current_ip == registered_ip:
        logger.info("IP unchanged, no update needed")
        return

    logger.info("IP changed %s → %s, updating DNS record...", registered_ip, current_ip)
    client.update_record(
        config.domain, config.hostname, current_ip, config.ttl, config.record_type
    )

    verified_ip = client.get_registered_ip(config.domain, config.hostname, config.record_type)
    if verified_ip != current_ip:
        raise RuntimeError(
            f"Update verification failed: expected {current_ip}, got {verified_ip}"
        )

    logger.info("Successfully updated %s.%s to %s", config.hostname, config.domain, current_ip)
