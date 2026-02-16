"""mcp-ynab MCP server."""

from contextlib import asynccontextmanager

from fastmcp import FastMCP

from mcp_ynab.config import init_clients, close_clients
from mcp_ynab.tools import register_tools


@asynccontextmanager
async def lifespan(app):
    """Initialize provider clients on startup."""
    init_clients()
    try:
        yield
    finally:
        close_clients()


mcp = FastMCP("mcp-ynab", lifespan=lifespan)

register_tools(mcp)


def main():
    """Run the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
