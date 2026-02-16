"""Shared test fixtures."""

import pytest

from mcp_ynab.config import get_settings


@pytest.fixture(autouse=True)
def test_settings(monkeypatch):
    """Provide test settings with dummy values."""
    monkeypatch.setenv("MCP_YNAB_API_KEY", "test-api-key-12345")
    monkeypatch.setenv("MCP_YNAB_BASE_URL", "https://api.ynab.com/v1")
    monkeypatch.setenv("MCP_YNAB_BUDGET_ID", "test-budget-id")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture(autouse=True)
def clear_rate_limit():
    """Clear rate limit tracking between tests."""
    from mcp_ynab.client import _request_timestamps
    _request_timestamps.clear()
    yield
    _request_timestamps.clear()


@pytest.fixture(autouse=True)
def clear_api_client_cache():
    """Clear cached API client between tests."""
    from mcp_ynab.client import get_api_client
    get_api_client.cache_clear()
    yield
    get_api_client.cache_clear()
