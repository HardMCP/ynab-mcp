"""Category tools."""

from datetime import date

import ynab

from fastmcp import FastMCP

from mcp_ynab.config import get_client
from mcp_ynab.currency import dollars_to_milliunits
from mcp_ynab.models.categories import Category, CategoryGroup, CategorySummary
from mcp_ynab.models.base import format_list


def register(mcp: FastMCP) -> None:
    """Register category tools."""

    @mcp.tool()
    async def list_category_groups(budget_id: str = "", provider: str = "") -> str:
        """List all category groups with their categories.

        Args:
            budget_id: Budget ID override (default: provider's configured budget)
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        api = client.categories_api()
        resp = await client.run_sync(api.get_categories, bid)
        groups = [
            CategoryGroup.from_sdk(g)
            for g in resp.data.category_groups
            if not g.deleted
        ]
        return format_list(groups)

    @mcp.tool()
    async def get_category(category_id: str, month: str = "", budget_id: str = "", provider: str = "") -> str:
        """Get category details (budgeted, activity, balance). Month format: YYYY-MM-01.

        Args:
            category_id: Category ID
            month: Month (YYYY-MM-01), default: current month
            budget_id: Budget ID override
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        api = client.categories_api()
        m = month or date.today().replace(day=1).isoformat()
        resp = await client.run_sync(api.get_month_category_by_id, bid, m, category_id)
        return Category.from_sdk(resp.data.category).to_text()

    @mcp.tool()
    async def get_available(budget_id: str = "", provider: str = "") -> str:
        """Get categories with positive available balance (available to spend).

        Args:
            budget_id: Budget ID override
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        api = client.categories_api()
        resp = await client.run_sync(api.get_categories, bid)
        result = []
        for g in resp.data.category_groups:
            if g.deleted or g.hidden:
                continue
            for c in (g.categories or []):
                if c.deleted or c.hidden:
                    continue
                if c.balance > 0:
                    result.append(CategorySummary(
                        name=c.name, group_name=g.name, balance=c.balance / 1000,
                    ))
        return format_list(result)

    @mcp.tool()
    async def get_overspent(budget_id: str = "", provider: str = "") -> str:
        """Get overspent categories (negative balance).

        Args:
            budget_id: Budget ID override
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        api = client.categories_api()
        resp = await client.run_sync(api.get_categories, bid)
        result = []
        for g in resp.data.category_groups:
            if g.deleted or g.hidden:
                continue
            for c in (g.categories or []):
                if c.deleted or c.hidden:
                    continue
                if c.balance < 0:
                    result.append(CategorySummary(
                        name=c.name, group_name=g.name, balance=c.balance / 1000,
                    ))
        return format_list(result)

    @mcp.tool()
    async def update_category_budget(
        category_id: str,
        budgeted: float,
        month: str = "",
        budget_id: str = "",
        provider: str = "",
    ) -> str:
        """Update budgeted amount for a category in a month. Amount in dollars.

        Args:
            category_id: Category ID
            budgeted: Amount in dollars
            month: Month (YYYY-MM-01), default: current month
            budget_id: Budget ID override
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        m = month or date.today().replace(day=1).isoformat()
        api = client.categories_api()
        wrapper = ynab.PatchMonthCategoryWrapper(
            category=ynab.SaveMonthCategory(budgeted=dollars_to_milliunits(budgeted))
        )
        resp = await client.run_sync(api.update_month_category, bid, m, category_id, wrapper)
        return Category.from_sdk(resp.data.category).to_text()
