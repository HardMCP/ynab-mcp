"""Configuration — multi-provider env-based config.

Env pattern: YNAB_PROVIDER__{NAME}__{FIELD}=value

Fields per provider:
  type      — ynab (required, default: ynab)
  token     — personal access token (required)
  budget_id — budget ID or "last-used" (optional, default: last-used)
  base_url  — API base URL (optional)

Backward compat: YNAB_API_KEY / MCP_YNAB_API_KEY / MCP_YNAB_BUDGET_ID
"""

from __future__ import annotations

import os
import re
from typing import Any

from mcp_ynab.clients.ynab import YNABClient

_clients: dict[str, YNABClient] = {}
_default_provider: str = ""


def parse_providers(prefix: str = "YNAB_PROVIDER") -> dict[str, dict[str, Any]]:
    """Parse {PREFIX}__{NAME}__{FIELD} env vars into named config dicts."""
    pattern = re.compile(rf"^{prefix}__(\w+)__(\w+)$", re.IGNORECASE)
    providers: dict[str, dict[str, Any]] = {}
    for key, value in os.environ.items():
        m = pattern.match(key)
        if m:
            name = m.group(1).lower()
            field = m.group(2).lower()
            providers.setdefault(name, {})[field] = value
    return providers


def _legacy_provider() -> dict[str, dict[str, Any]] | None:
    """Build a provider from legacy env vars if no YNAB_PROVIDER__ vars exist."""
    token = os.environ.get("YNAB_API_KEY") or os.environ.get("MCP_YNAB_API_KEY")
    if not token:
        return None
    return {
        "default": {
            "type": "ynab",
            "token": token,
            "budget_id": os.environ.get("MCP_YNAB_BUDGET_ID", "last-used"),
            "base_url": os.environ.get("MCP_YNAB_BASE_URL", ""),
        }
    }


def _build_clients() -> dict[str, YNABClient]:
    """Instantiate clients from env config."""
    providers = parse_providers()
    if not providers:
        providers = _legacy_provider() or {}

    clients: dict[str, YNABClient] = {}
    for name, cfg in providers.items():
        ptype = cfg.get("type", "ynab").lower()
        if ptype != "ynab":
            raise ValueError(
                f"Unknown provider type '{ptype}' for YNAB_PROVIDER__{name.upper()}. "
                f"Supported: ynab"
            )
        clients[name] = YNABClient(cfg)
    return clients


def init_clients() -> None:
    """Initialize global client registry (called from server lifespan)."""
    global _clients, _default_provider
    _clients = _build_clients()
    if _clients:
        _default_provider = next(iter(_clients))


def close_clients() -> None:
    """Close all clients."""
    _clients.clear()


def get_client(provider: str = "") -> YNABClient:
    """Get a client by provider name. Empty = default (first configured)."""
    if not _clients:
        raise RuntimeError(
            "No YNAB providers configured. Set YNAB_PROVIDER__*__* env vars "
            "or legacy YNAB_API_KEY / MCP_YNAB_API_KEY."
        )
    name = provider.lower() if provider else _default_provider
    if name not in _clients:
        available = ", ".join(_clients)
        raise ValueError(f"Provider '{name}' not found. Available: {available}")
    return _clients[name]


def list_provider_names() -> list[str]:
    """Return list of configured provider names."""
    return list(_clients)
