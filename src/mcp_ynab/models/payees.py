"""Payee models."""

from __future__ import annotations
from pydantic import BaseModel


class Payee(BaseModel):
    id: str
    name: str
    transfer_account_id: str | None = None

    @classmethod
    def from_api(cls, data: dict) -> Payee:
        return cls(
            id=data["id"],
            name=data.get("name") or "",
            transfer_account_id=data.get("transfer_account_id"),
        )

    @classmethod
    def from_sdk(cls, p) -> Payee:
        return cls(
            id=p.id,
            name=p.name or "",
            transfer_account_id=p.transfer_account_id if hasattr(p, "transfer_account_id") else None,
        )

    def to_text(self) -> str:
        lines = [f"{self.id}: {self.name}"]
        if self.transfer_account_id:
            lines[0] += f" (transfer: {self.transfer_account_id})"
        return lines[0]
