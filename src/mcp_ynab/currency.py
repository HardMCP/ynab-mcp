"""YNAB currency helpers. YNAB uses milliunits (1000 = $1.00)."""


def milliunits_to_dollars(milliunits: int) -> float:
    """Convert YNAB milliunits to dollar amount."""
    return milliunits / 1000.0


def dollars_to_milliunits(dollars: float) -> int:
    """Convert dollar amount to YNAB milliunits."""
    return int(round(dollars * 1000))


def format_amount(milliunits: int) -> dict:
    """Return both human-readable and raw amounts."""
    return {
        "amount": milliunits_to_dollars(milliunits),
        "amount_milliunits": milliunits,
    }
