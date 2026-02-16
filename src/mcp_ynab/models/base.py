"""Base model with structured text output."""

from __future__ import annotations

import pydantic


class MCPBaseModel(pydantic.BaseModel):
    """Base model with structured text output."""

    def __str__(self) -> str:
        lines = ["==="]
        for field_name, value in self:
            if value or value == 0:  # skip empty strings, None, empty lists
                if isinstance(value, list):
                    value = ", ".join(str(v) for v in value)
                lines.append(f"{field_name}: {value}")
        lines.append("===")
        return "\n".join(lines)


def format_list(items: list) -> str:
    """Format a list of models as structured text."""
    if not items:
        return "no results"
    return "\n".join(str(item) for item in items)
