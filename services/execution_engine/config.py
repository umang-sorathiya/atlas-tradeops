from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
COMMANDS_CHANNEL = "atlas:commands"
LOG_LEVEL = os.getenv("LOG_LEVEL", "info").upper()
PAPER_TRADING_DEFAULT = os.getenv("PAPER_TRADING_DEFAULT", "true").lower() == "true"

# How often the worker re-evaluates every live-armed strategy/account pair.
POLL_INTERVAL_SECONDS = int(os.getenv("EXECUTION_POLL_INTERVAL_SECONDS", "60"))
