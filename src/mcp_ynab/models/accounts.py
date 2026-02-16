"""Account models."""

from __future__ import annotations
from pydantic import BaseModel


class Account(BaseModel):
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

    def to_text(self) -> str:
        lines = [
            "===",
            f"id: {self.id}",
            f"name: {self.name}",
            f"type: {self.type}",
            f"balance: ${self.balance:.2f}",
            f"cleared: ${self.cleared_balance:.2f}",
            f"uncleared: ${self.uncleared_balance:.2f}",
            f"on_budget: {self.on_budget}",
            f"closed: {self.closed}",
        ]
        if self.note:
            lines.append("---")
            lines.append(self.note)
        lines.append("===")
        return "\n".join(lines)


class AccountSummary(BaseModel):
    id: str
    name: str
    type: str
    balance: float  # dollars

    @classmethod
    def from_sdk(cls, a) -> AccountSummary:
        return cls(id=a.id, name=a.name, type=a.type, balance=a.balance / 1000)

    def to_text(self) -> str:
        return f"{self.name} ({self.type}): ${self.balance:.2f}"
