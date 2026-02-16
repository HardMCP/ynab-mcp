"""Provider management tools."""

from fastmcp import FastMCP

from mcp_ynab.config import get_client, list_provider_names


def register(mcp: FastMCP) -> None:
    """Register provider tools."""

    @mcp.tool()
    async def list_providers() -> str:
        """List configured YNAB providers.

        Returns provider names, types, and default budget IDs."""
        names = list_provider_names()
        if not names:
            return "no providers configured"
        lines = []
        for name in names:
            client = get_client(name)
            lines.append(f"- {name}: budget_id={client.budget_id}")
        return "\n".join(lines)
