"""Category models."""

from __future__ import annotations
from pydantic import BaseModel


class Category(BaseModel):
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

    def to_text(self) -> str:
        lines = [
            "===",
            f"id: {self.id}",
            f"name: {self.name}",
            f"group: {self.group_name}",
            f"budgeted: ${self.budgeted:.2f}",
            f"activity: ${self.activity:.2f}",
            f"balance: ${self.balance:.2f}",
        ]
        if self.goal_type:
            lines.append(f"goal: {self.goal_type}")
            if self.goal_target is not None:
                lines.append(f"goal_target: ${self.goal_target:.2f}")
        lines.append("===")
        return "\n".join(lines)


class CategoryGroup(BaseModel):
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

    def to_text(self) -> str:
        lines = [f"=== {self.name} ==="]
        for c in self.categories:
            lines.append(f"  {c.name}: ${c.balance:.2f} (budgeted ${c.budgeted:.2f}, activity ${c.activity:.2f})")
        lines.append("===")
        return "\n".join(lines)


class CategorySummary(BaseModel):
    name: str
    group_name: str = ""
    balance: float = 0.0  # dollars

    def to_text(self) -> str:
        return f"{self.group_name}/{self.name}: ${self.balance:.2f}"
