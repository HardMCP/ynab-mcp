"""Reconciliation and reporting tools — composite/custom tools."""

from datetime import date, timedelta

from fastmcp import FastMCP

from mcp_ynab.config import get_client
from mcp_ynab.currency import milliunits_to_dollars
from mcp_ynab.models.categories import CategorySummary
from mcp_ynab.models.transactions import Transaction, ReconciliationBreak
from mcp_ynab.models.reports import DebtSummary, DebtAccount, BudgetSummary, HealthCheck, DailyReport
from mcp_ynab.tools.transactions import _txn_to_dict


_DEBT_TYPES = {"creditCard", "lineOfCredit", "mortgage", "autoLoan", "studentLoan", "personalLoan", "otherDebt"}


def register(mcp: FastMCP) -> None:
    """Register report/reconciliation tools."""

    @mcp.tool()
    async def get_debt(budget_id: str = "", provider: str = "") -> str:
        """Get credit card & loan balances.

        Args:
            budget_id: Budget ID override
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        api = client.accounts_api()
        resp = await client.run_sync(api.get_accounts, bid)
        debt_accounts = []
        for a in resp.data.accounts:
            if not a.deleted and not a.closed and a.type in _DEBT_TYPES:
                debt_accounts.append(DebtAccount(name=a.name, balance=a.balance / 1000))
        total = sum(da.balance for da in debt_accounts)
        return DebtSummary(accounts=debt_accounts, total_debt=total).to_text()

    @mcp.tool()
    async def get_summary(budget_id: str = "", provider: str = "") -> str:
        """Quick budget overview: total available, total debt, overspent count.

        Args:
            budget_id: Budget ID override
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id

        cat_api = client.categories_api()
        cat_resp = await client.run_sync(cat_api.get_categories, bid)
        total_available = 0
        overspent_count = 0
        for g in cat_resp.data.category_groups:
            if g.deleted or g.hidden:
                continue
            for c in (g.categories or []):
                if c.deleted or c.hidden:
                    continue
                if c.balance > 0:
                    total_available += c.balance
                elif c.balance < 0:
                    overspent_count += 1

        acct_api = client.accounts_api()
        acct_resp = await client.run_sync(acct_api.get_accounts, bid)
        total_debt = sum(
            a.balance for a in acct_resp.data.accounts
            if not a.deleted and not a.closed and a.type in _DEBT_TYPES
        )

        return BudgetSummary(
            total_available=milliunits_to_dollars(total_available),
            total_debt=milliunits_to_dollars(total_debt),
            overspent_count=overspent_count,
        ).to_text()

    @mcp.tool()
    async def health_check(budget_id: str = "", provider: str = "") -> str:
        """Budget health check for heartbeat: pending count, duplicates, uncategorized, overspent.

        Args:
            budget_id: Budget ID override
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        txn_api = client.transactions_api()

        unapproved_resp = await client.run_sync(txn_api.get_transactions, bid, type="unapproved")
        pending = [t for t in unapproved_resp.data.transactions if t.cleared == "uncleared"]

        uncat_resp = await client.run_sync(txn_api.get_transactions, bid, type="uncategorized")
        uncategorized = [t for t in uncat_resp.data.transactions if not t.deleted]

        cat_api = client.categories_api()
        cat_resp = await client.run_sync(cat_api.get_categories, bid)
        overspent_issues = []
        for g in cat_resp.data.category_groups:
            if g.deleted or g.hidden:
                continue
            for c in (g.categories or []):
                if c.deleted or c.hidden:
                    continue
                if c.balance < 0:
                    overspent_issues.append(f"{g.name}/{c.name}: ${c.balance / 1000:.2f}")

        issues = []
        if pending:
            issues.append(f"{len(pending)} pending transactions")
        if uncategorized:
            issues.append(f"{len(uncategorized)} uncategorized transactions")
        if overspent_issues:
            issues.extend(overspent_issues)

        return HealthCheck(
            pending_count=len(pending),
            uncategorized_count=len(uncategorized),
            overspent_count=len(overspent_issues),
            issues=issues,
        ).to_text()

    @mcp.tool()
    async def daily_report(budget_id: str = "", provider: str = "") -> str:
        """Comprehensive daily report: available categories, overspent, reconciliation breaks with recommendations.

        Args:
            budget_id: Budget ID override
            provider: Provider instance name (empty = default provider)
        """
        client = get_client(provider)
        bid = budget_id or client.budget_id
        today = date.today()

        cat_api = client.categories_api()
        cat_resp = await client.run_sync(cat_api.get_categories, bid)
        available = []
        overspent = []
        for g in cat_resp.data.category_groups:
            if g.deleted or g.hidden:
                continue
            for c in (g.categories or []):
                if c.deleted or c.hidden:
                    continue
                cs = CategorySummary(name=c.name, group_name=g.name, balance=c.balance / 1000)
                if c.balance > 0:
                    available.append(cs)
                elif c.balance < 0:
                    overspent.append(cs)

        since = (today - timedelta(days=30)).isoformat()
        txn_api = client.transactions_api()
        txn_resp = await client.run_sync(txn_api.get_transactions, bid, since_date=since)
        txns = [_txn_to_dict(t) for t in txn_resp.data.transactions if not t.deleted]

        breaks = []
        imported = [t for t in txns if t.get("import_id") and t["cleared"] != "reconciled"]
        manual_uncleared = [t for t in txns if not t.get("import_id") and t["cleared"] == "uncleared"]

        for man in manual_uncleared:
            man_date = date.fromisoformat(man["date"])
            age_days = (today - man_date).days
            man_txn = Transaction.from_api(man)
            amount_matches = [imp for imp in imported if imp["amount"] == man["amount"]]
            if amount_matches:
                match_txn = Transaction.from_api(amount_matches[0])
                breaks.append(ReconciliationBreak(
                    transaction=man_txn,
                    break_type="potential_match",
                    recommendation="Match these two",
                    matched_transaction=match_txn,
                ))
            elif age_days > 10:
                breaks.append(ReconciliationBreak(
                    transaction=man_txn,
                    break_type="aged_manual",
                    recommendation="Consider deleting",
                ))
            else:
                breaks.append(ReconciliationBreak(
                    transaction=man_txn,
                    break_type="pending_manual",
                    recommendation="Wait for bank side",
                ))

        manual_amounts = {t["amount"] for t in manual_uncleared}
        for imp in imported:
            if imp["cleared"] == "uncleared" and imp["amount"] not in manual_amounts:
                breaks.append(ReconciliationBreak(
                    transaction=Transaction.from_api(imp),
                    break_type="bank_import_only",
                    recommendation="Bank import - categorize or enter matching manual",
                ))

        summary = f"{len(available)} available, {len(overspent)} overspent, {len(breaks)} breaks"

        return DailyReport(
            date=today.isoformat(),
            available_categories=available,
            overspent_categories=overspent,
            breaks=breaks,
            summary=summary,
        ).to_text()
