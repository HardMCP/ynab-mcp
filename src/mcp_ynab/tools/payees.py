"""Payee tools."""

from fastmcp import FastMCP

from mcp_ynab.config import get_client
from mcp_ynab.models.payees import Payee
from mcp_ynab.models.transactions import Transaction
from mcp_ynab.models.base import format_list


def register(mcp: FastMCP) -> None:
    """Register payee tools."""

    @mcp.tool()
    async def list_payees(budget_id: str = "", provider: str = "") -> str:
        """List all payees.

        Args:
            budget_id: Budget ID override
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        api = client.payees_api()
        resp = await client.run_sync(api.get_payees, bid)
        payees = [Payee.from_sdk(p) for p in resp.data.payees if not p.deleted]
        return format_list(payees)

    @mcp.tool()
    async def get_payee(payee_id: str, budget_id: str = "", provider: str = "") -> str:
        """Get payee details.

        Args:
            payee_id: Payee ID
            budget_id: Budget ID override
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        api = client.payees_api()
        resp = await client.run_sync(api.get_payee_by_id, bid, payee_id)
        return Payee.from_sdk(resp.data.payee).to_text()

    @mcp.tool()
    async def list_payee_transactions(payee_id: str, since_date: str = "", budget_id: str = "", provider: str = "") -> str:
        """List transactions for a payee.

        Args:
            payee_id: Payee ID
            since_date: Filter transactions since this date (YYYY-MM-DD)
            budget_id: Budget ID override
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        api = client.transactions_api()
        kwargs = {}
        if since_date:
            kwargs["since_date"] = since_date
        resp = await client.run_sync(api.get_transactions_by_payee, bid, payee_id, **kwargs)
        txns = [Transaction.from_sdk(t) for t in resp.data.transactions if not t.deleted]
        return format_list(txns)
