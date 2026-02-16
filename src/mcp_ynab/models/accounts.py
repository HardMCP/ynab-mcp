"""Account models."""

from __future__ import annotations

from mcp_ynab.models.base import MCPBaseModel


class Account(MCPBaseModel):
    id: str
    name: str
    type: str
    on_budget: bool
    closed: bool
    balance: float  # dollars
    cleared_balance: float  # dollars
    uncleared_balance: float  # dollars
    note: str | None = None

    @classmethod
    def from_api(cls, data: dict) -> Account:
        return cls(
            id=data["id"],
            name=data["name"],
            type=data["type"],
            on_budget=data.get("on_budget", True),
            closed=data.get("closed", False),
            balance=data["balance"] / 1000,
            cleared_balance=data.get("cleared_balance", 0) / 1000,
            uncleared_balance=data.get("uncleared_balance", 0) / 1000,
            note=data.get("note"),
        )

    @classmethod
    def from_sdk(cls, a) -> Account:
        return cls(
            id=a.id,
            name=a.name,
            type=a.type,
            on_budget=a.on_budget,
            closed=a.closed,
            balance=a.balance / 1000,
            cleared_balance=a.cleared_balance / 1000,
            uncleared_balance=a.uncleared_balance / 1000,
            note=a.note,
        )

class AccountSummary(MCPBaseModel):
    id: str
    name: str
    type: str
    balance: float  # dollars

    @classmethod
    def from_sdk(cls, a) -> AccountSummary:
        return cls(id=a.id, name=a.name, type=a.type, balance=a.balance / 1000)
