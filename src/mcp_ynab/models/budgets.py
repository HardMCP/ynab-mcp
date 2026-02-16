"""Budget models."""

from __future__ import annotations

from mcp_ynab.models.base import MCPBaseModel


class Budget(MCPBaseModel):
    id: str
    name: str
    last_modified_on: str | None = None
    currency_format: str | None = None
    date_format: str | None = None

    @classmethod
    def from_api(cls, data: dict) -> Budget:
        cf = data.get("currency_format")
        df = data.get("date_format")
        return cls(
            id=data["id"],
            name=data["name"],
            last_modified_on=str(data.get("last_modified_on") or ""),
            currency_format=cf.get("iso_code") if isinstance(cf, dict) else str(cf) if cf else None,
            date_format=df.get("format") if isinstance(df, dict) else str(df) if df else None,
        )

    @classmethod
    def from_sdk(cls, b) -> Budget:
        cf = b.currency_format
        df = b.date_format
        return cls(
            id=b.id,
            name=b.name,
            last_modified_on=str(b.last_modified_on) if b.last_modified_on else None,
            currency_format=cf.iso_code if cf else None,
            date_format=df.format if df else None,
        )

class BudgetSettings(MCPBaseModel):
    currency_format: str | None = None
    date_format: str | None = None

    @classmethod
    def from_sdk(cls, s) -> BudgetSettings:
        cf = s.currency_format
        df = s.date_format
        return cls(
            currency_format=cf.iso_code if cf else None,
            date_format=df.format if df else None,
        )
