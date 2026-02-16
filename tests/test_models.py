"""Tests for Pydantic models — parsing and structured text output."""

from mcp_ynab.models.accounts import Account, AccountSummary
from mcp_ynab.models.transactions import Transaction, SubTransaction, DuplicateMatch, TransactionSummary
from mcp_ynab.models.categories import Category, CategoryGroup, CategorySummary
from mcp_ynab.models.payees import Payee
from mcp_ynab.models.budgets import Budget
from mcp_ynab.models.reports import DebtSummary, DebtAccount, BudgetSummary, HealthCheck, DailyReport
from mcp_ynab.models.base import format_list
from tests.factories import make_account, make_transaction, make_category


class TestAccountModel:
    def test_from_api(self):
        a = Account.from_api(make_account())
        assert a.id == "acct-1"
        assert a.name == "Checking"
        assert a.balance == 500.0
        assert a.cleared_balance == 450.0
        assert a.uncleared_balance == 50.0

    def test_to_text(self):
        a = Account.from_api(make_account())
        text = a.to_text()
        assert "id: acct-1" in text
        assert "balance: $500.00" in text
        assert "===" in text

    def test_to_text_with_note(self):
        a = Account.from_api(make_account(note="Test note"))
        text = a.to_text()
        assert "Test note" in text


class TestTransactionModel:
    def test_from_api(self):
        t = Transaction.from_api(make_transaction())
        assert t.id == "txn-1"
        assert t.amount == -25.0
        assert t.amount_milliunits == -25000
        assert t.payee_name == "Grocery Store"
        assert t.category_name == "Groceries"

    def test_to_text(self):
        t = Transaction.from_api(make_transaction())
        text = t.to_text()
        assert "amount: $-25.00" in text
        assert "payee: Grocery Store" in text
        assert "no memo" in text

    def test_to_text_with_memo(self):
        t = Transaction.from_api(make_transaction(memo="Weekly groceries"))
        text = t.to_text()
        assert "Weekly groceries" in text
        assert "no memo" not in text

    def test_with_subtransactions(self):
        t = Transaction.from_api(make_transaction(subtransactions=[
            {"id": "sub-1", "amount": -10000, "payee_name": "Sub", "category_name": "Cat", "memo": ""},
        ]))
        assert len(t.subtransactions) == 1
        assert t.subtransactions[0].amount == -10.0
        text = t.to_text()
        assert "sub:" in text


class TestCategoryModel:
    def test_from_api(self):
        c = Category.from_api(make_category(), group_name="Immediate Obligations")
        assert c.id == "cat-1"
        assert c.name == "Groceries"
        assert c.budgeted == 300.0
        assert c.activity == -150.0
        assert c.balance == 150.0
        assert c.group_name == "Immediate Obligations"

    def test_to_text(self):
        c = Category.from_api(make_category(), group_name="Immediate Obligations")
        text = c.to_text()
        assert "balance: $150.00" in text
        assert "group: Immediate Obligations" in text


class TestPayeeModel:
    def test_from_api(self):
        p = Payee.from_api({"id": "p1", "name": "Test Payee"})
        assert p.id == "p1"
        assert p.name == "Test Payee"

    def test_to_text(self):
        p = Payee(id="p1", name="Test Payee")
        assert "Test Payee" in p.to_text()


class TestBudgetModel:
    def test_from_api(self):
        b = Budget.from_api({"id": "b1", "name": "My Budget", "last_modified_on": "2026-02-15"})
        assert b.id == "b1"
        assert b.name == "My Budget"

    def test_to_text(self):
        b = Budget(id="b1", name="My Budget", last_modified_on="2026-02-15")
        text = b.to_text()
        assert "name: My Budget" in text


class TestReportModels:
    def test_debt_summary(self):
        ds = DebtSummary(
            accounts=[DebtAccount(name="Visa", balance=-1500.0)],
            total_debt=-1500.0,
        )
        text = ds.to_text()
        assert "Visa: $-1500.00" in text
        assert "total: $-1500.00" in text

    def test_budget_summary(self):
        bs = BudgetSummary(total_available=5000.0, total_debt=-1500.0, overspent_count=2)
        text = bs.to_text()
        assert "available: $5000.00" in text
        assert "overspent: 2" in text

    def test_health_check(self):
        hc = HealthCheck(pending_count=3, uncategorized_count=1, overspent_count=2, issues=["3 pending"])
        assert hc.needs_attention is True
        text = hc.to_text()
        assert "pending: 3" in text
        assert "⚠ 3 pending" in text

    def test_health_check_all_clear(self):
        hc = HealthCheck()
        assert hc.needs_attention is False


class TestFormatList:
    def test_empty_list(self):
        assert format_list([]) == "no results"

    def test_list_of_models(self):
        payees = [Payee(id="p1", name="A"), Payee(id="p2", name="B")]
        text = format_list(payees)
        assert "p1: A" in text
        assert "p2: B" in text


class TestDuplicateMatch:
    def test_to_text(self):
        t1 = Transaction.from_api(make_transaction(id="t1"))
        t2 = Transaction.from_api(make_transaction(id="t2"))
        dm = DuplicateMatch(transaction1=t1, transaction2=t2)
        text = dm.to_text()
        assert "DUPLICATE MATCH" in text
        assert "id: t1" in text
        assert "id: t2" in text
