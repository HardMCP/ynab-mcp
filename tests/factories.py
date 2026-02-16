"""Test data factories — return dicts compatible with _format_txn and logic functions."""


def make_account(**overrides):
    defaults = {
        "id": "acct-1",
        "name": "Checking",
        "type": "checking",
        "on_budget": True,
        "closed": False,
        "deleted": False,
        "balance": 500000,
        "cleared_balance": 450000,
        "uncleared_balance": 50000,
        "note": None,
    }
    defaults.update(overrides)
    return defaults


def make_transaction(**overrides):
    defaults = {
        "id": "txn-1",
        "date": "2026-02-10",
        "amount": -25000,
        "payee_name": "Grocery Store",
        "payee_id": "payee-1",
        "category_name": "Groceries",
        "category_id": "cat-1",
        "memo": "",
        "cleared": "cleared",
        "approved": True,
        "flag_color": None,
        "account_name": "Checking",
        "account_id": "acct-1",
        "import_id": None,
        "deleted": False,
        "subtransactions": [],
    }
    defaults.update(overrides)
    return defaults


def make_category(**overrides):
    defaults = {
        "id": "cat-1",
        "name": "Groceries",
        "hidden": False,
        "deleted": False,
        "budgeted": 300000,
        "activity": -150000,
        "balance": 150000,
        "goal_type": None,
    }
    defaults.update(overrides)
    return defaults


def make_category_group(**overrides):
    defaults = {
        "id": "grp-1",
        "name": "Immediate Obligations",
        "hidden": False,
        "deleted": False,
        "categories": [make_category()],
    }
    defaults.update(overrides)
    return defaults
