"""Transaction models."""

from __future__ import annotations
from pydantic import BaseModel


class SubTransaction(BaseModel):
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

    def to_text(self) -> str:
        lines = [
            f"  sub: ${self.amount:.2f} | {self.payee_name or 'no payee'} | {self.category_name or 'no category'}",
        ]
        if self.memo:
            lines.append(f"    memo: {self.memo}")
        return "\n".join(lines)


class Transaction(BaseModel):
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

    def to_text(self) -> str:
        lines = [
            "===",
            f"id: {self.id}",
            f"date: {self.date}",
            f"amount: ${self.amount:.2f}",
            f"payee: {self.payee_name}",
            f"category: {self.category_name}",
            f"account: {self.account_name}",
            f"cleared: {self.cleared}",
        ]
        if self.flag_color:
            lines.append(f"flag: {self.flag_color}")
        lines.append("---")
        if self.memo:
            lines.append(self.memo)
        else:
            lines.append("no memo")
        for sub in self.subtransactions:
            lines.append(sub.to_text())
        lines.append("===")
        return "\n".join(lines)


class TransactionSummary(BaseModel):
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

    def to_text(self) -> str:
        return f"{self.date} | ${self.amount:.2f} | {self.payee_name} | {self.category_name} | {self.cleared}"


class DuplicateMatch(BaseModel):
    transaction1: Transaction
    transaction2: Transaction
    reason: str = "Same amount, close dates, similar payee"

    def to_text(self) -> str:
        lines = [
            "===",
            "DUPLICATE MATCH",
            f"reason: {self.reason}",
            "--- txn 1 ---",
            f"id: {self.transaction1.id}",
            f"date: {self.transaction1.date}",
            f"amount: ${self.transaction1.amount:.2f}",
            f"payee: {self.transaction1.payee_name}",
            "--- txn 2 ---",
            f"id: {self.transaction2.id}",
            f"date: {self.transaction2.date}",
            f"amount: ${self.transaction2.amount:.2f}",
            f"payee: {self.transaction2.payee_name}",
            "recommendation: Match these two",
            "===",
        ]
        return "\n".join(lines)


class ReconciliationBreak(BaseModel):
    transaction: Transaction
    break_type: str
    recommendation: str
    matched_transaction: Transaction | None = None

    def to_text(self) -> str:
        t = self.transaction
        lines = [
            "===",
            f"break_type: {self.break_type}",
            f"id: {t.id}",
            f"date: {t.date}",
            f"amount: ${t.amount:.2f}",
            f"payee: {t.payee_name}",
            f"recommendation: {self.recommendation}",
        ]
        if self.matched_transaction:
            m = self.matched_transaction
            lines.append(f"matched_id: {m.id}")
            lines.append(f"matched_payee: {m.payee_name}")
        lines.append("===")
        return "\n".join(lines)
