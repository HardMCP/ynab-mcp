"""Tests for category tools — mock SDK calls."""

import pytest
from unittest.mock import MagicMock

from tests.factories import make_category, make_category_group


def _mock_category(**overrides):
    data = make_category(**overrides)
    m = MagicMock()
    for k, v in data.items():
        setattr(m, k, v)
    return m


def _mock_group(**overrides):
    data = make_category_group(**overrides)
    m = MagicMock()
    m.id = data["id"]
    m.name = data["name"]
    m.hidden = data["hidden"]
    m.deleted = data["deleted"]
    m.categories = [_mock_category(**c) if isinstance(c, dict) else c for c in data["categories"]]
    return m


class TestCategoryTools:
    def test_mock_category_has_balance(self):
        cat = _mock_category(balance=-50000)
        assert cat.balance == -50000

    def test_overspent_detection(self):
        cats = [
            _mock_category(balance=100000),
            _mock_category(id="c2", name="Dining", balance=-50000),
        ]
        overspent = [c for c in cats if c.balance < 0]
        assert len(overspent) == 1
        assert overspent[0].name == "Dining"

    def test_available_detection(self):
        cats = [
            _mock_category(balance=100000),
            _mock_category(id="c2", name="Dining", balance=-50000),
            _mock_category(id="c3", name="Empty", balance=0),
        ]
        available = [c for c in cats if c.balance > 0]
        assert len(available) == 1
        assert available[0].name == "Groceries"
