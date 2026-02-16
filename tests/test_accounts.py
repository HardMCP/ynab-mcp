"""Tests for account models and logic."""

from tests.factories import make_account
from mcp_ynab.models.accounts import Account


class TestAccountModel:
    def test_from_api(self):
        a = Account.from_api(make_account())
        assert a.id == "acct-1"
        assert a.name == "Checking"
        assert a.balance == 500.0
        assert a.cleared_balance == 450.0
        assert a.uncleared_balance == 50.0

    def test_from_api_credit_card(self):
        a = Account.from_api(make_account(id="a2", name="Visa", type="creditCard", balance=-150000))
        assert a.balance == -150.0
        assert a.type == "creditCard"

    def test_filter_deleted(self):
        accounts = [
            make_account(),
            make_account(id="a2", name="Old", deleted=True),
        ]
        active = [a for a in accounts if not a["deleted"]]
        assert len(active) == 1
        assert active[0]["name"] == "Checking"
