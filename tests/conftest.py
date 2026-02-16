"""Shared test fixtures for mcp-ynab.

Unit tests use mock SDK calls (no server needed).
Integration tests use WireMock containers (docker compose up).
"""

import os

import pytest

from mcp_ynab.config import _clients
from mcp_ynab.clients.ynab import _request_timestamps

# WireMock URL (matches docker-compose.yml)
WIREMOCK_URL = os.getenv("WIREMOCK_URL", "http://localhost:8183")


@pytest.fixture(autouse=True)
def test_settings(monkeypatch):
    """Provide test settings with dummy values."""
    monkeypatch.setenv("MCP_YNAB_API_KEY", "test-api-key-12345")
    monkeypatch.setenv("MCP_YNAB_BASE_URL", WIREMOCK_URL)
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
