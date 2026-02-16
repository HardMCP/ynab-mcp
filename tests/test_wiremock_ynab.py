"""Integration tests for YNAB client against WireMock.

The YNAB SDK's base URL is overridden to point at WireMock.
Run: cd tests/wiremock && docker compose up -d && cd ../.. && uv run pytest tests/test_wiremock_ynab.py -v
"""

import os

import pytest
import pytest_asyncio
import ynab

from mcp_ynab.clients.ynab import YNABClient

pytestmark = [pytest.mark.integration, pytest.mark.asyncio]

WIREMOCK_URL = os.getenv("WIREMOCK_URL", "http://localhost:8183")


@pytest_asyncio.fixture
async def ynab_client():
    """YNAB client with SDK pointed at WireMock."""
    config = {
        "token": "test-token",
        "budget_id": "budget-1",
    }
    client = YNABClient(config)
    # Override SDK host to WireMock
    client._api_client.configuration.host = WIREMOCK_URL
    yield client


async def test_list_budgets(ynab_client):
    """GET /v1/budgets — list all budgets."""
    api = ynab_client.budgets_api()
    result = await ynab_client.run_sync(api.get_budgets)
    assert len(result.data.budgets) >= 1
    assert result.data.budgets[0].name == "My Budget"


async def test_list_accounts(ynab_client):
    """GET /v1/budgets/{id}/accounts — list budget accounts."""
    api = ynab_client.accounts_api()
    result = await ynab_client.run_sync(api.get_accounts, "budget-1")
    assert len(result.data.accounts) >= 1
    assert result.data.accounts[0].name == "Checking"


async def test_get_account(ynab_client):
    """GET /v1/budgets/{id}/accounts/{id} — single account."""
    api = ynab_client.accounts_api()
    result = await ynab_client.run_sync(api.get_account_by_id, "budget-1", "acct-1")
    assert result.data.account.name == "Checking"
    assert result.data.account.balance == 500000


async def test_list_transactions(ynab_client):
    """GET /v1/budgets/{id}/transactions — list transactions."""
    api = ynab_client.transactions_api()
    result = await ynab_client.run_sync(api.get_transactions, "budget-1")
    assert len(result.data.transactions) >= 1
    assert result.data.transactions[0].payee_name == "Grocery Store"


async def test_list_categories(ynab_client):
    """GET /v1/budgets/{id}/categories — category groups with categories."""
    api = ynab_client.categories_api()
    result = await ynab_client.run_sync(api.get_categories, "budget-1")
    groups = result.data.category_groups
    assert len(groups) >= 1
    assert groups[0].name == "Immediate Obligations"
    assert len(groups[0].categories) >= 1


async def test_list_payees(ynab_client):
    """GET /v1/budgets/{id}/payees — list all payees."""
    api = ynab_client.payees_api()
    result = await ynab_client.run_sync(api.get_payees, "budget-1")
    assert len(result.data.payees) >= 1
    assert result.data.payees[0].name == "Grocery Store"
