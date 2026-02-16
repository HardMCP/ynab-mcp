"""Integration tests for YNABClient against Prism mock.

Run with: uv run pytest tests/test_ynab.py -m integration
Requires: docker compose -f tests/docker-compose.yml up -d
"""

import pytest

from mcp_ynab.models import (
    Budget, Account, Transaction, Category, CategoryGroup, Payee,
)

pytestmark = [pytest.mark.integration, pytest.mark.asyncio]

BUDGET_ID = "default"


class TestBudgets:
    async def test_list_budgets(self, client):
        api = client.budgets_api()
        resp = await client.run_sync(api.get_budgets)
        assert resp.data is not None
        assert hasattr(resp.data, "budgets")
        budgets = resp.data.budgets
        assert isinstance(budgets, list)
        if budgets:
            b = Budget.from_sdk(budgets[0])
            assert b.id is not None
            assert isinstance(b.name, str)

    async def test_get_budget(self, client):
        api = client.budgets_api()
        resp = await client.run_sync(api.get_budget_by_id, BUDGET_ID)
        assert resp.data is not None
        b = Budget.from_sdk(resp.data.budget)
        assert b.id is not None


class TestAccounts:
    async def test_list_accounts(self, client):
        api = client.accounts_api()
        resp = await client.run_sync(api.get_accounts, BUDGET_ID)
        assert resp.data is not None
        accounts = resp.data.accounts
        assert isinstance(accounts, list)
        if accounts:
            a = Account.from_sdk(accounts[0])
            assert a.id is not None
            assert isinstance(a.name, str)
            assert isinstance(a.balance, float)

    async def test_get_account(self, client):
        api = client.accounts_api()
        # First get an account id from the list
        list_resp = await client.run_sync(api.get_accounts, BUDGET_ID)
        if list_resp.data.accounts:
            acct_id = list_resp.data.accounts[0].id
            resp = await client.run_sync(api.get_account_by_id, BUDGET_ID, acct_id)
            assert resp.data is not None
            a = Account.from_sdk(resp.data.account)
            assert a.id == acct_id


class TestTransactions:
    async def test_list_transactions(self, client):
        api = client.transactions_api()
        resp = await client.run_sync(api.get_transactions, BUDGET_ID)
        assert resp.data is not None
        txns = resp.data.transactions
        assert isinstance(txns, list)
        if txns:
            t = Transaction.from_sdk(txns[0])
            assert t.id is not None
            assert isinstance(t.amount, float)

    async def test_list_transactions_with_since_date(self, client):
        api = client.transactions_api()
        resp = await client.run_sync(api.get_transactions, BUDGET_ID, since_date="2024-01-01")
        assert resp.data is not None
        assert isinstance(resp.data.transactions, list)

    async def test_get_transaction(self, client):
        api = client.transactions_api()
        list_resp = await client.run_sync(api.get_transactions, BUDGET_ID)
        if list_resp.data.transactions:
            txn_id = list_resp.data.transactions[0].id
            resp = await client.run_sync(api.get_transaction_by_id, BUDGET_ID, txn_id)
            assert resp.data is not None
            t = Transaction.from_sdk(resp.data.transaction)
            assert t.id == txn_id

    async def test_list_transactions_by_account(self, client):
        acct_api = client.accounts_api()
        acct_resp = await client.run_sync(acct_api.get_accounts, BUDGET_ID)
        if acct_resp.data.accounts:
            acct_id = acct_resp.data.accounts[0].id
            api = client.transactions_api()
            resp = await client.run_sync(api.get_transactions_by_account, BUDGET_ID, acct_id)
            assert resp.data is not None
            assert isinstance(resp.data.transactions, list)

    async def test_unapproved_transactions(self, client):
        api = client.transactions_api()
        resp = await client.run_sync(api.get_transactions, BUDGET_ID, type="unapproved")
        assert resp.data is not None

    async def test_uncategorized_transactions(self, client):
        api = client.transactions_api()
        resp = await client.run_sync(api.get_transactions, BUDGET_ID, type="uncategorized")
        assert resp.data is not None


class TestCategories:
    async def test_list_categories(self, client):
        api = client.categories_api()
        resp = await client.run_sync(api.get_categories, BUDGET_ID)
        assert resp.data is not None
        groups = resp.data.category_groups
        assert isinstance(groups, list)
        if groups:
            g = CategoryGroup.from_sdk(groups[0])
            assert g.id is not None
            assert isinstance(g.name, str)

    async def test_get_category(self, client):
        api = client.categories_api()
        list_resp = await client.run_sync(api.get_categories, BUDGET_ID)
        groups = list_resp.data.category_groups
        # Find first non-empty group
        for g in groups:
            if g.categories:
                cat_id = g.categories[0].id
                resp = await client.run_sync(
                    api.get_month_category_by_id, BUDGET_ID, "2024-01-01", cat_id,
                )
                assert resp.data is not None
                c = Category.from_sdk(resp.data.category)
                assert c.id == cat_id
                break


class TestPayees:
    async def test_list_payees(self, client):
        api = client.payees_api()
        resp = await client.run_sync(api.get_payees, BUDGET_ID)
        assert resp.data is not None
        payees = resp.data.payees
        assert isinstance(payees, list)
        if payees:
            p = Payee.from_sdk(payees[0])
            assert p.id is not None
            assert isinstance(p.name, str)

    async def test_get_payee(self, client):
        api = client.payees_api()
        list_resp = await client.run_sync(api.get_payees, BUDGET_ID)
        if list_resp.data.payees:
            payee_id = list_resp.data.payees[0].id
            resp = await client.run_sync(api.get_payee_by_id, BUDGET_ID, payee_id)
            assert resp.data is not None
            p = Payee.from_sdk(resp.data.payee)
            assert p.id == payee_id

    async def test_list_payee_transactions(self, client):
        api = client.payees_api()
        list_resp = await client.run_sync(api.get_payees, BUDGET_ID)
        if list_resp.data.payees:
            payee_id = list_resp.data.payees[0].id
            txn_api = client.transactions_api()
            resp = await client.run_sync(txn_api.get_transactions_by_payee, BUDGET_ID, payee_id)
            assert resp.data is not None
            assert isinstance(resp.data.transactions, list)
