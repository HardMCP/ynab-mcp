"""Category models."""

from __future__ import annotations

from mcp_ynab.models.base import MCPBaseModel


class Category(MCPBaseModel):
    id: str
    name: str
    group_name: str = ""
    budgeted: float = 0.0  # dollars
    activity: float = 0.0  # dollars
    balance: float = 0.0  # dollars
    goal_type: str | None = None
    goal_target: float | None = None  # dollars

    @classmethod
    def from_api(cls, data: dict, group_name: str = "") -> Category:
        return cls(
            id=data["id"],
            name=data["name"],
            group_name=group_name,
            budgeted=data.get("budgeted", 0) / 1000,
            activity=data.get("activity", 0) / 1000,
            balance=data.get("balance", 0) / 1000,
            goal_type=data.get("goal_type"),
            goal_target=data["goal_target"] / 1000 if data.get("goal_target") else None,
        )

    @classmethod
    def from_sdk(cls, c, group_name: str = "") -> Category:
        return cls(
            id=c.id,
            name=c.name,
            group_name=group_name,
            budgeted=c.budgeted / 1000,
            activity=c.activity / 1000,
            balance=c.balance / 1000,
            goal_type=c.goal_type,
            goal_target=c.goal_target / 1000 if c.goal_target else None,
        )

class CategoryGroup(MCPBaseModel):
    id: str
    name: str
    categories: list[Category] = []

    @classmethod
    def from_sdk(cls, g) -> CategoryGroup:
        cats = [
            Category.from_sdk(c, group_name=g.name)
            for c in (g.categories or [])
            if not c.deleted
        ]
        return cls(id=g.id, name=g.name, categories=cats)

class CategorySummary(MCPBaseModel):
    name: str
    group_name: str = ""
    balance: float = 0.0  # dollars
