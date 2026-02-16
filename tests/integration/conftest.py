"""Fixtures for YNAB Prism mock integration tests."""

import pytest
import httpx

from mcp_ynab.clients.ynab import YNABClient

PRISM_URL = "http://localhost:4040/v1"
MOCK_BUDGET_ID = "default"


@pytest.fixture
def ynab_client():
    """YNABClient with SDK pointed at Prism mock on port 4040."""
    client = YNABClient(config={
        "token": "test-token",
        "budget_id": MOCK_BUDGET_ID,
    })
    # Override the SDK's host to point at Prism
    client._api_client.configuration.host = PRISM_URL
    return client


@pytest.fixture
def client(ynab_client):
    """Alias for consistency."""
    return ynab_client


@pytest.fixture(scope="session", autouse=True)
def prism_health_check():
    """Verify Prism is running before tests start."""
    try:
        resp = httpx.get(
            "http://localhost:4040/v1/budgets",
            headers={"Authorization": "Bearer test"},
            timeout=5,
        )
        return True
    except httpx.ConnectError:
        pytest.skip("Prism mock not running on port 4040 — run: docker compose -f tests/docker-compose.yml up -d")
