"""Auto-register all tool modules."""

from fastmcp import FastMCP

from mcp_ynab.tools import budgets as budgets_tools
from mcp_ynab.tools import accounts as accounts_tools
from mcp_ynab.tools import transactions as transactions_tools
from mcp_ynab.tools import categories as categories_tools
from mcp_ynab.tools import payees as payees_tools
from mcp_ynab.tools import reports as reports_tools
from mcp_ynab.tools import providers as providers_tools


def register_tools(mcp: FastMCP) -> None:
    """Register all tools with the MCP server."""
    providers_tools.register(mcp)
    budgets_tools.register(mcp)
    accounts_tools.register(mcp)
    transactions_tools.register(mcp)
    categories_tools.register(mcp)
    payees_tools.register(mcp)
    reports_tools.register(mcp)
