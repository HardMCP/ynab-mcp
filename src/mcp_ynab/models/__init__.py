from mcp_ynab.models.base import MCPBaseModel
"""Pydantic models for YNAB data with structured text output."""

from mcp_ynab.models.budgets import Budget, BudgetSettings
from mcp_ynab.models.accounts import Account, AccountSummary
from mcp_ynab.models.transactions import (
    Transaction, SubTransaction, TransactionSummary,
    DuplicateMatch, ReconciliationBreak,
)
from mcp_ynab.models.categories import Category, CategoryGroup, CategorySummary
from mcp_ynab.models.payees import Payee
from mcp_ynab.models.reports import DebtSummary, BudgetSummary, HealthCheck, DailyReport
from mcp_ynab.models.base import format_list

__all__ = [
    "Budget", "BudgetSettings",
    "Account", "AccountSummary",
    "Transaction", "SubTransaction", "TransactionSummary",
    "DuplicateMatch", "ReconciliationBreak",
    "Category", "CategoryGroup", "CategorySummary",
    "Payee",
    "DebtSummary", "BudgetSummary", "HealthCheck", "DailyReport",
    "format_list",
]
