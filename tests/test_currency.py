"""Tests for currency conversion helpers."""

from mcp_ynab.currency import milliunits_to_dollars, dollars_to_milliunits, format_amount


def test_milliunits_to_dollars():
    assert milliunits_to_dollars(1000) == 1.0
    assert milliunits_to_dollars(-25000) == -25.0
    assert milliunits_to_dollars(0) == 0.0
    assert milliunits_to_dollars(1500) == 1.5
    assert milliunits_to_dollars(999) == 0.999


def test_dollars_to_milliunits():
    assert dollars_to_milliunits(1.0) == 1000
    assert dollars_to_milliunits(-25.0) == -25000
    assert dollars_to_milliunits(0) == 0
    assert dollars_to_milliunits(1.5) == 1500
    assert dollars_to_milliunits(99.99) == 99990


def test_format_amount():
    result = format_amount(25000)
    assert result == {"amount": 25.0, "amount_milliunits": 25000}

    result = format_amount(-5000)
    assert result == {"amount": -5.0, "amount_milliunits": -5000}
