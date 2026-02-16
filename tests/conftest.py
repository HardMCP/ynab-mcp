"""Shared test fixtures."""

import pytest

from mcp_ynab.config import _clients, init_clients, close_clients
from mcp_ynab.clients.ynab import _request_timestamps


@pytest.fixture(autouse=True)
def test_settings(monkeypatch):
    """Provide test settings with dummy values."""
    monkeypatch.setenv("MCP_YNAB_API_KEY", "test-api-key-12345")
    monkeypatch.setenv("MCP_YNAB_BASE_URL", "https://api.ynab.com/v1")
    monkeypatch.setenv("MCP_YNAB_BUDGET_ID", "test-budget-id")
    _clients.clear()
    yield
    _clients.clear()


@pytest.fixture(autouse=True)
def clear_rate_limit():
    """Clear rate limit tracking between tests."""
    _request_timestamps.clear()
    yield
    _request_timestamps.clear()
