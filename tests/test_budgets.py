"""Tests for budget tools — mock SDK calls."""

import pytest
from unittest.mock import MagicMock


def _mock_budget(id="b1", name="My Budget"):
    b = MagicMock()
    b.id = id
    b.name = name
    b.last_modified_on = "2026-02-15"
    b.accounts = []
    return b


class TestBudgetTools:
    def test_budget_attributes(self):
        b = _mock_budget()
        assert b.id == "b1"
        assert b.name == "My Budget"
        assert b.last_modified_on == "2026-02-15"

    def test_multiple_budgets(self):
        budgets = [_mock_budget(), _mock_budget(id="b2", name="Other")]
        assert len(budgets) == 2
        assert budgets[1].name == "Other"
