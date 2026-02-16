"""Budget tools."""

from fastmcp import FastMCP

from mcp_ynab.config import get_client
from mcp_ynab.models.budgets import Budget, BudgetSettings
from mcp_ynab.models.base import format_list


def register(mcp: FastMCP) -> None:
    """Register budget tools."""

    @mcp.tool()
    async def list_budgets(provider: str = "") -> str:
        """List all YNAB budgets.

        Args:
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        api = client.budgets_api()
        resp = await client.run_sync(api.get_budgets)
        budgets = [Budget.from_sdk(b) for b in resp.data.budgets]
        return format_list(budgets)

    @mcp.tool()
    async def get_budget(budget_id: str = "", provider: str = "") -> str:
        """Get budget details (name, last modified, accounts, etc.).

        Args:
            budget_id: Budget ID override (default: provider's configured budget)
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        api = client.budgets_api()
        resp = await client.run_sync(api.get_budget_by_id, bid)
        return Budget.from_sdk(resp.data.budget).to_text()

    @mcp.tool()
    async def get_budget_settings(budget_id: str = "", provider: str = "") -> str:
        """Get budget settings (currency format, date format).

        Args:
            budget_id: Budget ID override (default: provider's configured budget)
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        api = client.budgets_api()
        resp = await client.run_sync(api.get_budget_settings_by_id, bid)
        return BudgetSettings.from_sdk(resp.data.settings).to_text()
