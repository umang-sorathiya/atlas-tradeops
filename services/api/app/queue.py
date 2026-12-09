"""Publishes commands (live-toggle, kill-switch) from the API to the
execution engine over Redis pub/sub. This is what lets `docker compose
up -d redis` + restarting the web app never interrupt a live position --
the API just drops a message on the channel; the execution engine picks
it up on its own poll loop.
"""

from __future__ import annotations

import json
import logging
import os

logger = logging.getLogger("atlas.queue")

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
COMMANDS_CHANNEL = "atlas:commands"

_redis_client = None


def _get_client():
    global _redis_client
    if _redis_client is not None:
        return _redis_client
    try:
        import redis

        _redis_client = redis.from_url(REDIS_URL)
        _redis_client.ping()
    except Exception as exc:  # noqa: BLE001 - Redis being down shouldn't 500 the API
        logger.warning("Redis unavailable (%s); commands will not reach the execution engine.", exc)
        _redis_client = None
    return _redis_client


def publish_command(command_type: str, payload: dict) -> bool:
    """Returns True if the command was published, False if Redis wasn't
    reachable (the caller should still persist the intent to the store
    so the execution engine's next poll picks it up as a fallback)."""
    client = _get_client()
    if client is None:
        return False
    try:
        client.publish(COMMANDS_CHANNEL, json.dumps({"type": command_type, "payload": payload}))
        return True
    except Exception as exc:  # noqa: BLE001
        logger.warning("Failed to publish command %s: %s", command_type, exc)
        return False
