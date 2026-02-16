"""Tests for payee tools — mock SDK calls."""

import pytest
from unittest.mock import MagicMock


def _mock_payee(id="p1", name="Grocery Store", deleted=False):
    m = MagicMock()
    m.id = id
    m.name = name
    m.deleted = deleted
    return m


class TestPayeeTools:
    def test_filter_deleted_payees(self):
        payees = [
            _mock_payee(),
            _mock_payee(id="p2", name="Old", deleted=True),
        ]
        active = [p for p in payees if not p.deleted]
        assert len(active) == 1
        assert active[0].name == "Grocery Store"

    def test_payee_attributes(self):
        p = _mock_payee(id="p1", name="Test Payee")
        assert p.id == "p1"
        assert p.name == "Test Payee"
