from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from .schemas import (
    AccountCreate,
    AccountRecord,
    QueuedCommand,
    StrategyAccountLinkCreate,
    StrategyAccountLinkRecord,
    StrategyCreate,
    StrategyRecord,
)


@dataclass
class InMemoryStore:
    strategies: dict[UUID, StrategyRecord] = field(default_factory=dict)
    accounts: dict[UUID, AccountRecord] = field(default_factory=dict)
    links: dict[UUID, StrategyAccountLinkRecord] = field(default_factory=dict)
    commands: list[QueuedCommand] = field(default_factory=list)
    kill_switch_enabled: bool = False

    def create_strategy(self, user_id: UUID, payload: StrategyCreate) -> StrategyRecord:
        strategy = StrategyRecord(
            id=uuid4(),
            user_id=user_id,
            created_at=now(),
            **payload.model_dump(),
        )
        self.strategies[strategy.id] = strategy
        return strategy

    def list_strategies(self, user_id: UUID) -> list[StrategyRecord]:
        return [strategy for strategy in self.strategies.values() if strategy.user_id == user_id]

    def get_strategy(self, user_id: UUID, strategy_id: UUID) -> StrategyRecord | None:
        strategy = self.strategies.get(strategy_id)
        if strategy and strategy.user_id == user_id:
            return strategy
        return None

    def create_account(self, user_id: UUID, payload: AccountCreate) -> AccountRecord:
        account = AccountRecord(
            id=uuid4(),
            user_id=user_id,
            created_at=now(),
            **payload.model_dump(),
        )
        self.accounts[account.id] = account
        return account

    def list_accounts(self, user_id: UUID) -> list[AccountRecord]:
        return [account for account in self.accounts.values() if account.user_id == user_id]

    def create_link(self, user_id: UUID, payload: StrategyAccountLinkCreate) -> StrategyAccountLinkRecord:
        link = StrategyAccountLinkRecord(
            id=uuid4(),
            user_id=user_id,
            created_at=now(),
            **payload.model_dump(),
        )
        self.links[link.id] = link
        return link

    def queue_command(self, user_id: UUID, command_type: str, payload: dict[str, Any]) -> QueuedCommand:
        command = QueuedCommand(
            command_id=uuid4(),
            user_id=user_id,
            command_type=command_type,
            payload=payload,
            queued_at=now(),
        )
        self.commands.append(command)
        return command

    def set_link_live_state(self, user_id: UUID, strategy_id: UUID, account_id: UUID, enabled: bool) -> None:
        for link_id, link in self.links.items():
            if link.user_id == user_id and link.strategy_id == strategy_id and link.account_id == account_id:
                self.links[link_id] = link.model_copy(
                    update={
                        "live_enabled": enabled,
                        "paper_trading": not enabled,
                        "status": "live" if enabled else "paused",
                    }
                )

    def set_kill_switch(self, enabled: bool) -> None:
        self.kill_switch_enabled = enabled


def now() -> datetime:
    return datetime.now(UTC)
