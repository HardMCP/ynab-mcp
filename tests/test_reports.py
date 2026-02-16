"""Tests for report/reconciliation tools — logic tests."""

import pytest
from unittest.mock import MagicMock

from tests.factories import make_account, make_category


_DEBT_TYPES = {"creditCard", "lineOfCredit", "mortgage", "autoLoan", "studentLoan", "personalLoan", "otherDebt"}


class TestReportTools:
    def test_debt_filter(self):
        accounts = [
            make_account(id="a1", type="checking", balance=500000),
            make_account(id="a2", type="creditCard", balance=-150000),
            make_account(id="a3", type="lineOfCredit", balance=-200000),
        ]
        debt = [a for a in accounts if a["type"] in _DEBT_TYPES and not a["deleted"] and not a["closed"]]
        assert len(debt) == 2
        total_debt = sum(a["balance"] for a in debt)
        assert total_debt == -350000

    def test_summary_logic(self):
        cats = [
            make_category(balance=100000),
            make_category(id="c2", name="Dining", balance=-20000),
            make_category(id="c3", name="Empty", balance=0),
        ]
        total_available = sum(c["balance"] for c in cats if c["balance"] > 0)
        overspent_count = sum(1 for c in cats if c["balance"] < 0)
        assert total_available == 100000
        assert overspent_count == 1

    def test_health_check_needs_attention(self):
        pending = 2
        uncategorized = 1
        overspent = 0
        needs_attention = pending > 0 or uncategorized > 0 or overspent > 0
        assert needs_attention is True

    def test_health_check_all_clear(self):
        needs_attention = 0 > 0 or 0 > 0 or 0 > 0
        assert needs_attention is False


class TestSecretProtection:
    def test_api_key_not_exposed(self):
        from mcp_ynab.config import get_settings
        settings = get_settings()
        assert "test-api-key-12345" not in str(settings)
        assert "test-api-key-12345" not in repr(settings)
        assert settings.api_key.get_secret_value() == "test-api-key-12345"
