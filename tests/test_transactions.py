"""Tests for transaction tools — logic functions tested with dicts."""

from tests.factories import make_transaction
from mcp_ynab.models.transactions import Transaction
from mcp_ynab.tools.transactions import _find_duplicates_logic, _find_matches_logic


class TestTransactionFromApi:
    def test_from_api_dict(self):
        txn = make_transaction()
        t = Transaction.from_api(txn)
        assert t.amount == -25.0
        assert t.amount_milliunits == -25000
        assert t.payee_name == "Grocery Store"
        assert t.id == "txn-1"

    def test_from_api_with_subtransactions(self):
        txn = make_transaction(subtransactions=[
            {"id": "sub-1", "amount": -10000, "payee_name": "Sub", "category_name": "Cat", "memo": ""},
        ])
        t = Transaction.from_api(txn)
        assert len(t.subtransactions) == 1
        assert t.subtransactions[0].amount == -10.0


class TestFindDuplicates:
    def test_finds_same_amount_close_dates(self):
        txns = [
            make_transaction(id="t1", amount=-10000, date="2026-02-10", payee_name="Store A"),
            make_transaction(id="t2", amount=-10000, date="2026-02-11", payee_name="Store A"),
        ]
        result = _find_duplicates_logic(txns, days_window=3)
        assert len(result) == 1
        assert result[0].transaction1.id == "t1"
        assert result[0].transaction2.id == "t2"

    def test_no_match_different_amounts(self):
        txns = [
            make_transaction(id="t1", amount=-10000, date="2026-02-10"),
            make_transaction(id="t2", amount=-20000, date="2026-02-10"),
        ]
        result = _find_duplicates_logic(txns, days_window=3)
        assert len(result) == 0

    def test_no_match_far_dates(self):
        txns = [
            make_transaction(id="t1", amount=-10000, date="2026-02-01"),
            make_transaction(id="t2", amount=-10000, date="2026-02-15"),
        ]
        result = _find_duplicates_logic(txns, days_window=3)
        assert len(result) == 0

    def test_no_match_different_payees(self):
        txns = [
            make_transaction(id="t1", amount=-10000, date="2026-02-10", payee_name="Alpha Store"),
            make_transaction(id="t2", amount=-10000, date="2026-02-10", payee_name="Zebra Market"),
        ]
        result = _find_duplicates_logic(txns, days_window=3)
        assert len(result) == 0


class TestFindMatches:
    def test_finds_split_match(self):
        txns = [
            make_transaction(
                id="imp-1", import_id="YNAB:123", cleared="cleared", amount=-50000,
                subtransactions=[
                    {"id": "sub-1", "amount": -30000, "payee_name": "Item A", "category_name": "Cat A", "memo": ""},
                    {"id": "sub-2", "amount": -20000, "payee_name": "Item B", "category_name": "Cat B", "memo": ""},
                ],
            ),
            make_transaction(id="man-1", import_id=None, cleared="uncleared", amount=-30000),
        ]
        result = _find_matches_logic(txns)
        assert len(result) == 1
        assert "man-1" in result[0]

    def test_no_match_without_splits(self):
        txns = [
            make_transaction(id="imp-1", import_id="YNAB:123", subtransactions=[]),
            make_transaction(id="man-1", import_id=None, cleared="uncleared"),
        ]
        result = _find_matches_logic(txns)
        assert len(result) == 0


class TestSecretProtection:
    def test_api_key_not_exposed(self):
        from mcp_ynab.config import get_settings
        settings = get_settings()
        assert "test-api-key-12345" not in str(settings)
        assert "test-api-key-12345" not in repr(settings)
        assert settings.api_key.get_secret_value() == "test-api-key-12345"
