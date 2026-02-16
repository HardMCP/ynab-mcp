"""Transaction tools — CRUD and custom queries."""

from datetime import date, timedelta
from difflib import SequenceMatcher

import ynab

from fastmcp import FastMCP

from mcp_ynab.config import get_client
from mcp_ynab.currency import dollars_to_milliunits
from mcp_ynab.models.transactions import Transaction, DuplicateMatch
from mcp_ynab.models.base import format_list


def _txn_to_dict(t) -> dict:
    """Convert SDK transaction to a dict for logic functions."""
    if isinstance(t, dict):
        return t
    return {
        "id": t.id,
        "date": str(t.var_date) if t.var_date else "",
        "amount": t.amount,
        "payee_name": t.payee_name,
        "payee_id": t.payee_id,
        "category_name": t.category_name,
        "category_id": t.category_id,
        "memo": t.memo,
        "cleared": t.cleared,
        "approved": t.approved,
        "flag_color": t.flag_color,
        "account_name": t.account_name,
        "account_id": t.account_id,
        "import_id": t.import_id,
        "deleted": t.deleted,
        "subtransactions": [
            {
                "id": s.id,
                "amount": s.amount,
                "payee_name": s.payee_name,
                "category_name": s.category_name,
                "memo": s.memo,
            }
            for s in (t.subtransactions or [])
        ],
    }


def _find_duplicates_logic(txns: list[dict], days_window: int = 3) -> list[DuplicateMatch]:
    """Find likely duplicate transactions (pure logic, no API calls)."""
    duplicates = []
    seen = set()
    for i, a in enumerate(txns):
        for b in txns[i + 1:]:
            if (a["id"], b["id"]) in seen or (b["id"], a["id"]) in seen:
                continue
            if a["amount"] != b["amount"]:
                continue
            try:
                da = date.fromisoformat(a.get("var_date", a.get("date", "")))
                db = date.fromisoformat(b.get("var_date", b.get("date", "")))
                if abs((da - db).days) > days_window:
                    continue
            except ValueError:
                continue
            pa = (a.get("payee_name") or "").lower()
            pb = (b.get("payee_name") or "").lower()
            if pa and pb and SequenceMatcher(None, pa, pb).ratio() < 0.6:
                continue
            seen.add((a["id"], b["id"]))
            duplicates.append(DuplicateMatch(
                transaction1=Transaction.from_api(a),
                transaction2=Transaction.from_api(b),
                reason="Same amount, close dates, similar payee",
            ))
    return duplicates


def _find_matches_logic(txns: list[dict]) -> list[str]:
    """Find split transaction matches (pure logic, no API calls)."""
    imported = [t for t in txns if t.get("import_id") and t.get("subtransactions")]
    manual_uncleared = [t for t in txns if not t.get("import_id") and t.get("cleared") == "uncleared"]

    matches = []
    for imp in imported:
        for sub in imp.get("subtransactions", []):
            sub_amount = sub.get("amount") if isinstance(sub, dict) else sub.amount
            for man in manual_uncleared:
                if sub_amount == man["amount"]:
                    imp_txn = Transaction.from_api(imp)
                    man_txn = Transaction.from_api(man)
                    lines = [
                        "===",
                        "SPLIT MATCH",
                        f"imported: {imp_txn.id} ({imp_txn.payee_name}, ${imp_txn.amount:.2f})",
                        f"  sub: ${sub_amount / 1000:.2f} | {sub.get('payee_name', '')} | {sub.get('category_name', '')}",
                        f"manual: {man_txn.id} ({man_txn.payee_name}, ${man_txn.amount:.2f})",
                        "recommendation: Match these two",
                        "===",
                    ]
                    matches.append("\n".join(lines))
    return matches


def register(mcp: FastMCP) -> None:
    """Register transaction tools."""

    @mcp.tool()
    async def list_transactions(
        since_date: str = "",
        account_id: str = "",
        category_id: str = "",
        payee_id: str = "",
        type: str = "",
        budget_id: str = "",
        server_knowledge: int = 0,
        provider: str = "",
    ) -> str:
        """List transactions with optional filters. type can be 'uncategorized' or 'unapproved'. Returns server_knowledge for delta sync.

        Args:
            since_date: Filter since date (YYYY-MM-DD)
            account_id: Filter by account
            category_id: Filter by category
            payee_id: Filter by payee
            type: 'uncategorized' or 'unapproved'
            budget_id: Budget ID override
            server_knowledge: For delta sync
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        api = client.transactions_api()
        kwargs: dict = {}
        if since_date:
            kwargs["since_date"] = since_date
        if type:
            kwargs["type"] = type
        if server_knowledge:
            kwargs["last_knowledge_of_server"] = server_knowledge

        if account_id:
            resp = await client.run_sync(api.get_transactions_by_account, bid, account_id, **kwargs)
        elif category_id:
            resp = await client.run_sync(api.get_transactions_by_category, bid, category_id, **kwargs)
        elif payee_id:
            resp = await client.run_sync(api.get_transactions_by_payee, bid, payee_id, **kwargs)
        else:
            resp = await client.run_sync(api.get_transactions, bid, **kwargs)

        txns = [Transaction.from_sdk(t) for t in resp.data.transactions]
        header = f"server_knowledge: {resp.data.server_knowledge}\n"
        return header + format_list(txns)

    @mcp.tool()
    async def get_transaction(transaction_id: str, budget_id: str = "", provider: str = "") -> str:
        """Get transaction details.

        Args:
            transaction_id: Transaction ID
            budget_id: Budget ID override
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        api = client.transactions_api()
        resp = await client.run_sync(api.get_transaction_by_id, bid, transaction_id)
        return Transaction.from_sdk(resp.data.transaction).to_text()

    @mcp.tool()
    async def create_transaction(
        account_id: str,
        date: str,
        amount: float,
        payee_name: str = "",
        payee_id: str = "",
        category_id: str = "",
        memo: str = "",
        cleared: str = "uncleared",
        flag_color: str = "",
        budget_id: str = "",
        provider: str = "",
    ) -> str:
        """Create a new transaction. Amount in dollars (negative for outflow).

        Args:
            account_id: Account ID
            date: Transaction date (YYYY-MM-DD)
            amount: Amount in dollars (negative for outflow)
            payee_name: Payee name
            payee_id: Payee ID
            category_id: Category ID
            memo: Transaction memo
            cleared: cleared/uncleared/reconciled
            flag_color: Flag color
            budget_id: Budget ID override
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        api = client.transactions_api()
        txn_data: dict = {
            "account_id": account_id,
            "var_date": date,
            "amount": dollars_to_milliunits(amount),
            "cleared": cleared,
        }
        if payee_name:
            txn_data["payee_name"] = payee_name
        if payee_id:
            txn_data["payee_id"] = payee_id
        if category_id:
            txn_data["category_id"] = category_id
        if memo:
            txn_data["memo"] = memo
        if flag_color:
            txn_data["flag_color"] = flag_color

        wrapper = ynab.PostTransactionsWrapper(
            transaction=ynab.NewTransaction(**txn_data)
        )
        resp = await client.run_sync(api.create_transaction, bid, wrapper)
        return Transaction.from_sdk(resp.data.transaction).to_text()

    @mcp.tool()
    async def update_transaction(
        transaction_id: str,
        account_id: str = "",
        date: str = "",
        amount: float | None = None,
        payee_name: str = "",
        payee_id: str = "",
        category_id: str = "",
        memo: str = "",
        cleared: str = "",
        flag_color: str = "",
        budget_id: str = "",
        provider: str = "",
    ) -> str:
        """Update an existing transaction. Only provided fields are changed.

        Args:
            transaction_id: Transaction ID
            account_id: Account ID
            date: Transaction date (YYYY-MM-DD)
            amount: Amount in dollars
            payee_name: Payee name
            payee_id: Payee ID
            category_id: Category ID
            memo: Transaction memo
            cleared: cleared/uncleared/reconciled
            flag_color: Flag color
            budget_id: Budget ID override
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        api = client.transactions_api()
        txn_data: dict = {}
        if account_id:
            txn_data["account_id"] = account_id
        if date:
            txn_data["var_date"] = date
        if amount is not None:
            txn_data["amount"] = dollars_to_milliunits(amount)
        if payee_name:
            txn_data["payee_name"] = payee_name
        if payee_id:
            txn_data["payee_id"] = payee_id
        if category_id:
            txn_data["category_id"] = category_id
        if memo:
            txn_data["memo"] = memo
        if cleared:
            txn_data["cleared"] = cleared
        if flag_color:
            txn_data["flag_color"] = flag_color

        wrapper = ynab.PutTransactionWrapper(
            transaction=ynab.SaveTransactionWithOptionalFields(**txn_data)
        )
        resp = await client.run_sync(api.update_transaction, bid, transaction_id, wrapper)
        return Transaction.from_sdk(resp.data.transaction).to_text()

    @mcp.tool()
    async def list_pending(budget_id: str = "", provider: str = "") -> str:
        """List uncleared transactions needing review.

        Args:
            budget_id: Budget ID override
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        api = client.transactions_api()
        resp = await client.run_sync(api.get_transactions, bid, type="unapproved")
        txns = [Transaction.from_sdk(t) for t in resp.data.transactions if t.cleared == "uncleared"]
        return format_list(txns)

    @mcp.tool()
    async def find_duplicates(days_window: int = 3, budget_id: str = "", provider: str = "") -> str:
        """Find likely duplicate transactions (same amount within N days, fuzzy payee match).

        Args:
            days_window: Days to consider for date proximity
            budget_id: Budget ID override
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        since = (date.today() - timedelta(days=30)).isoformat()
        api = client.transactions_api()
        resp = await client.run_sync(api.get_transactions, bid, since_date=since)
        txns = [_txn_to_dict(t) for t in resp.data.transactions if not t.deleted]
        dupes = _find_duplicates_logic(txns, days_window)
        return format_list(dupes)

    @mcp.tool()
    async def find_matches(budget_id: str = "", provider: str = "") -> str:
        """Find split transaction matches for stores like Amazon/Target.

        Args:
            budget_id: Budget ID override
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        since = (date.today() - timedelta(days=30)).isoformat()
        api = client.transactions_api()
        resp = await client.run_sync(api.get_transactions, bid, since_date=since)
        txns = [_txn_to_dict(t) for t in resp.data.transactions if not t.deleted]
        matches = _find_matches_logic(txns)
        return "\n".join(matches) if matches else "no matches found"

    @mcp.tool()
    async def get_recent(days: int = 7, budget_id: str = "", provider: str = "") -> str:
        """Get recent transactions (last N days, default 7).

        Args:
            days: Number of days to look back
            budget_id: Budget ID override
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        since = (date.today() - timedelta(days=days)).isoformat()
        api = client.transactions_api()
        resp = await client.run_sync(api.get_transactions, bid, since_date=since)
        txns = [Transaction.from_sdk(t) for t in resp.data.transactions if not t.deleted]
        return format_list(txns)

    @mcp.tool()
    async def get_uncategorized(budget_id: str = "", provider: str = "") -> str:
        """Get transactions without a category.

        Args:
            budget_id: Budget ID override
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        api = client.transactions_api()
        resp = await client.run_sync(api.get_transactions, bid, type="uncategorized")
        txns = [Transaction.from_sdk(t) for t in resp.data.transactions if not t.deleted]
        return format_list(txns)
