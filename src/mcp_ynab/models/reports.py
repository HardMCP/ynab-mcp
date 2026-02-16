"""Report models."""

from __future__ import annotations

from mcp_ynab.models.base import MCPBaseModel

from mcp_ynab.models.categories import CategorySummary
from mcp_ynab.models.transactions import ReconciliationBreak


class DebtAccount(MCPBaseModel):
    name: str
    balance: float  # dollars

class DebtSummary(MCPBaseModel):
    accounts: list[DebtAccount] = []
    total_debt: float = 0.0  # dollars

class BudgetSummary(MCPBaseModel):
    total_available: float = 0.0
    total_debt: float = 0.0
    overspent_count: int = 0
    pending_count: int = 0
    uncategorized_count: int = 0

class HealthCheck(MCPBaseModel):
    pending_count: int = 0
    duplicate_count: int = 0
    uncategorized_count: int = 0
    overspent_count: int = 0
    issues: list[str] = []

    @property
    def needs_attention(self) -> bool:
        return self.pending_count > 0 or self.uncategorized_count > 0 or self.overspent_count > 0

class DailyReport(MCPBaseModel):
    date: str = ""
    available_categories: list[CategorySummary] = []
    overspent_categories: list[CategorySummary] = []
    breaks: list[ReconciliationBreak] = []
    summary: str = ""
