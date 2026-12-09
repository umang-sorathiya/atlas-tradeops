from __future__ import annotations

import os

from fastapi import APIRouter, HTTPException

from services.shared.store import DEFAULT_USER_ID, get_store

from ..models import AccountCreate, AccountOut

router = APIRouter(prefix="/accounts", tags=["accounts"])


def _to_out(record) -> AccountOut:
    return AccountOut(
        id=record.id,
        label=record.label,
        broker=record.broker,
        asset=record.asset,
        status=record.status,
        live_trading_enabled=record.live_trading_enabled,
        equity=record.equity,
        daily_pnl_pct=record.daily_pnl_pct,
    )


def _store_credential_ref(account_id: str, broker: str, credentials) -> str:
    """Encrypts and stores the real secret, returning an opaque reference
    -- never the plaintext key -- for the AccountRecord.

    Not implemented for real yet: this MVP has nowhere durable to put an
    encrypted blob (see services/shared/store.py's in-memory caveat), so
    it deliberately raises rather than pretending to be secure. Wire up
    before connecting a real account:
      1. Generate/store CREDENTIAL_ENCRYPTION_KEY (see .env.example) in a
         secrets manager, not in .env in production.
      2. Encrypt credentials with it (e.g. `cryptography`'s Fernet).
      3. Persist the ciphertext in Postgres (accounts.credential_ref),
         never in application logs.
    """
    if not os.getenv("CREDENTIAL_ENCRYPTION_KEY"):
        raise HTTPException(
            status_code=501,
            detail=(
                "CREDENTIAL_ENCRYPTION_KEY is not set. Real credential storage isn't "
                "wired up yet -- see the docstring in routers/accounts.py before "
                "connecting a live account."
            ),
        )
    raise HTTPException(status_code=501, detail="Credential encryption not implemented yet.")


@router.get("", response_model=list[AccountOut])
def list_accounts():
    store = get_store()
    return [_to_out(a) for a in store.list_accounts(DEFAULT_USER_ID)]


@router.post("", response_model=AccountOut)
def create_account(body: AccountCreate):
    store = get_store()
    credential_ref = _store_credential_ref(account_id="pending", broker=body.broker, credentials=body.credentials)
    record = store.create_account(
        user_id=DEFAULT_USER_ID,
        label=body.label,
        broker=body.broker,
        asset=body.asset,
        credential_ref=credential_ref,
    )
    return _to_out(record)
