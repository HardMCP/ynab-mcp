"""Report models."""

from __future__ import annotations
from pydantic import BaseModel

from mcp_ynab.models.categories import CategorySummary
from mcp_ynab.models.transactions import ReconciliationBreak


class DebtAccount(BaseModel):
    name: str
    balance: float  # dollars

    def to_text(self) -> str:
        return f"  {self.name}: ${self.balance:.2f}"


class DebtSummary(BaseModel):
    accounts: list[DebtAccount] = []
    total_debt: float = 0.0  # dollars

    def to_text(self) -> str:
        lines = ["=== DEBT SUMMARY ==="]
        for a in self.accounts:
            lines.append(a.to_text())
        lines.append(f"total: ${self.total_debt:.2f}")
        lines.append("===")
        return "\n".join(lines)


class BudgetSummary(BaseModel):
    total_available: float = 0.0
    total_debt: float = 0.0
    overspent_count: int = 0
    pending_count: int = 0
    uncategorized_count: int = 0

    def to_text(self) -> str:
        lines = [
            "=== BUDGET SUMMARY ===",
            f"available: ${self.total_available:.2f}",
            f"debt: ${self.total_debt:.2f}",
            f"overspent: {self.overspent_count}",
            f"pending: {self.pending_count}",
            f"uncategorized: {self.uncategorized_count}",
            "===",
        ]
        return "\n".join(lines)


class HealthCheck(BaseModel):
    pending_count: int = 0
    duplicate_count: int = 0
    uncategorized_count: int = 0
    overspent_count: int = 0
    issues: list[str] = []

    @property
    def needs_attention(self) -> bool:
        return self.pending_count > 0 or self.uncategorized_count > 0 or self.overspent_count > 0

    def to_text(self) -> str:
        lines = [
            "=== HEALTH CHECK ===",
            f"pending: {self.pending_count}",
            f"duplicates: {self.duplicate_count}",
            f"uncategorized: {self.uncategorized_count}",
            f"overspent: {self.overspent_count}",
        ]
        if self.issues:
            lines.append("---")
            for issue in self.issues:
                lines.append(f"⚠ {issue}")
        lines.append(f"needs_attention: {self.needs_attention}")
        lines.append("===")
        return "\n".join(lines)


class DailyReport(BaseModel):
    date: str = ""
    available_categories: list[CategorySummary] = []
    overspent_categories: list[CategorySummary] = []
    breaks: list[ReconciliationBreak] = []
    summary: str = ""

    def to_text(self) -> str:
        lines = [f"=== DAILY REPORT {self.date} ==="]

        if self.available_categories:
            lines.append("--- AVAILABLE ---")
            for c in self.available_categories:
                lines.append(f"  {c.to_text()}")

        if self.overspent_categories:
            lines.append("--- OVERSPENT ---")
            for c in self.overspent_categories:
                lines.append(f"  {c.to_text()}")

        if self.breaks:
            lines.append("--- RECONCILIATION BREAKS ---")
            for b in self.breaks:
                lines.append(b.to_text())

        lines.append("---")
        lines.append(self.summary or "no issues")
        lines.append("===")
        return "\n".join(lines)
