from __future__ import annotations

import logging
import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

logging.basicConfig(level=os.getenv("LOG_LEVEL", "info").upper())

from .routers import accounts, backtests, commands, dashboard, strategies, trades  # noqa: E402

app = FastAPI(title="Atlas TradeOps API", version="0.1.0")

_frontend_origin = os.getenv("NEXT_PUBLIC_APP_URL", "http://localhost:3000")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[_frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(strategies.router)
app.include_router(accounts.router)
app.include_router(backtests.router)
app.include_router(commands.router)
app.include_router(dashboard.router)
app.include_router(trades.router)


@app.get("/health")
def health():
    return {"status": "ok", "paper_trading_default": os.getenv("PAPER_TRADING_DEFAULT", "true")}
