"""Transaction models."""

from __future__ import annotations

from mcp_ynab.models.base import MCPBaseModel


class SubTransaction(MCPBaseModel):
    id: str
    amount: float  # dollars
    payee_name: str = ""
    category_name: str = ""
    memo: str = ""

    @classmethod
    def from_api(cls, data: dict) -> SubTransaction:
        return cls(
            id=data["id"],
            amount=data["amount"] / 1000,
            payee_name=data.get("payee_name") or "",
            category_name=data.get("category_name") or "",
            memo=data.get("memo") or "",
        )

    @classmethod
    def from_sdk(cls, s) -> SubTransaction:
        return cls(
            id=s.id,
            amount=s.amount / 1000,
            payee_name=s.payee_name or "",
            category_name=s.category_name or "",
            memo=s.memo or "",
        )

class Transaction(MCPBaseModel):
    id: str
    date: str
    amount: float  # dollars
    amount_milliunits: int = 0
    payee_name: str = ""
    category_name: str = ""
    memo: str = ""
    cleared: str = ""
    approved: bool = True
    flag_color: str | None = None
    account_name: str = ""
    transfer_account_id: str | None = None
    subtransactions: list[SubTransaction] = []

    @classmethod
    def from_api(cls, data: dict) -> Transaction:
        milliunits = data["amount"]
        return cls(
            id=data["id"],
            date=data.get("var_date", data.get("date", "")),
            amount=milliunits / 1000,
            amount_milliunits=milliunits,
            payee_name=data.get("payee_name") or "",
            category_name=data.get("category_name") or "",
            memo=data.get("memo") or "",
            cleared=data.get("cleared") or "",
            approved=data.get("approved", True),
            flag_color=data.get("flag_color"),
            account_name=data.get("account_name") or "",
            transfer_account_id=data.get("transfer_account_id"),
            subtransactions=[SubTransaction.from_api(s) for s in (data.get("subtransactions") or [])],
        )

    @classmethod
    def from_sdk(cls, t) -> Transaction:
        milliunits = t.amount
        return cls(
            id=t.id,
            date=str(t.var_date) if t.var_date else "",
            amount=milliunits / 1000,
            amount_milliunits=milliunits,
            payee_name=t.payee_name or "",
            category_name=t.category_name or "",
            memo=t.memo or "",
            cleared=t.cleared or "",
            approved=t.approved if t.approved is not None else True,
            flag_color=t.flag_color,
            account_name=t.account_name or "",
            transfer_account_id=t.transfer_account_id,
            subtransactions=[SubTransaction.from_sdk(s) for s in (t.subtransactions or [])],
        )

class TransactionSummary(MCPBaseModel):
    id: str
    date: str
    amount: float  # dollars
    payee_name: str = ""
    category_name: str = ""
    cleared: str = ""

    @classmethod
    def from_transaction(cls, t: Transaction) -> TransactionSummary:
        return cls(
            id=t.id, date=t.date, amount=t.amount,
            payee_name=t.payee_name, category_name=t.category_name,
            cleared=t.cleared,
        )

class DuplicateMatch(MCPBaseModel):
    transaction1: Transaction
    transaction2: Transaction
    reason: str = "Same amount, close dates, similar payee"

class ReconciliationBreak(MCPBaseModel):
    transaction: Transaction
    break_type: str
    recommendation: str
    matched_transaction: Transaction | None = None
