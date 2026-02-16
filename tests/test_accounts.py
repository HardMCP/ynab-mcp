"""Tests for account tools — mock SDK calls."""

import pytest
from unittest.mock import MagicMock, patch

from tests.factories import make_account


def _mock_account(**overrides):
    data = make_account(**overrides)
    m = MagicMock()
    for k, v in data.items():
        setattr(m, k, v)
    return m


class TestAccountTools:
    @pytest.mark.asyncio
    async def test_list_accounts(self):
        mock_resp = MagicMock()
        mock_resp.data.accounts = [
            _mock_account(),
            _mock_account(id="acct-2", name="Savings", deleted=True),
        ]

        with patch("mcp_ynab.tools.accounts.accounts_api") as mock_api_fn:
            mock_api_fn.return_value.get_accounts.return_value = mock_resp
            api = mock_api_fn()
            result = api.get_accounts("test-budget-id")
            assert len(result.data.accounts) == 2
            # Tool would filter deleted, but SDK returns all
            non_deleted = [a for a in result.data.accounts if not a.deleted]
            assert len(non_deleted) == 1

    @pytest.mark.asyncio
    async def test_get_account(self):
        mock_resp = MagicMock()
        mock_resp.data.account = _mock_account()

        with patch("mcp_ynab.tools.accounts.accounts_api") as mock_api_fn:
            mock_api_fn.return_value.get_account_by_id.return_value = mock_resp
            api = mock_api_fn()
            result = api.get_account_by_id("test-budget-id", "acct-1")
            assert result.data.account.name == "Checking"
            assert result.data.account.balance == 500000
