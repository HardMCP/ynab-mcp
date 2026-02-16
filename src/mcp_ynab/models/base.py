"""Base utilities for models."""

from pydantic import BaseModel


def format_list(items: list[BaseModel]) -> str:
    """Format a list of models as structured text."""
    if not items:
        return "no results"
    return "\n".join(item.to_text() for item in items)
