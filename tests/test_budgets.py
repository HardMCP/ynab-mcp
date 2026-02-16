"""Tests for budget models."""

from mcp_ynab.models.budgets import Budget


class TestBudgetModel:
    def test_from_api(self):
        b = Budget.from_api({
            "id": "b1",
            "name": "My Budget",
            "last_modified_on": "2026-02-15",
            "date_format": {"format": "MM/DD/YYYY"},
            "currency_format": {"iso_code": "USD"},
        })
        assert b.id == "b1"
        assert b.name == "My Budget"
        assert b.currency_format == "USD"

    def test_minimal(self):
        b = Budget.from_api({"id": "b1", "name": "Test"})
        assert b.name == "Test"
        assert b.currency_format is None
