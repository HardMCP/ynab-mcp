"""Account tools."""

from fastmcp import FastMCP

from mcp_ynab.config import get_client
from mcp_ynab.models.accounts import Account
from mcp_ynab.models.base import format_list


def register(mcp: FastMCP) -> None:
    """Register account tools."""

    @mcp.tool()
    async def list_accounts(budget_id: str = "", provider: str = "") -> str:
        """List all accounts (name, type, balance, cleared balance).

        Args:
            budget_id: Budget ID override (default: provider's configured budget)
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        api = client.accounts_api()
        resp = await client.run_sync(api.get_accounts, bid)
        accounts = [Account.from_sdk(a) for a in resp.data.accounts if not a.deleted]
        return format_list(accounts)

    @mcp.tool()
    async def get_account(account_id: str, budget_id: str = "", provider: str = "") -> str:
        """Get account details.

        Args:
            account_id: Account ID
            budget_id: Budget ID override (default: provider's configured budget)
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        api = client.accounts_api()
        resp = await client.run_sync(api.get_account_by_id, bid, account_id)
        return Account.from_sdk(resp.data.account).to_text()
