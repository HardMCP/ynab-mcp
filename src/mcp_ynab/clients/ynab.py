"""YNAB SDK client wrapper with rate limiting."""

import asyncio
import time
from typing import TypeVar, Callable, Any

import ynab

# Simple rate limiter: track request timestamps
_request_timestamps: list[float] = []
_RATE_LIMIT = 200  # requests per hour
_RATE_WINDOW = 3600  # seconds

T = TypeVar("T")


class RateLimitError(Exception):
    """Raised when YNAB rate limit would be exceeded."""
    pass


def _check_rate_limit() -> None:
    """Check if we're within rate limits."""
    now = time.time()
    cutoff = now - _RATE_WINDOW
    while _request_timestamps and _request_timestamps[0] < cutoff:
        _request_timestamps.pop(0)
    if len(_request_timestamps) >= _RATE_LIMIT:
        raise RateLimitError(
            f"YNAB rate limit ({_RATE_LIMIT}/hr) would be exceeded. "
            f"Try again in {int(_request_timestamps[0] + _RATE_WINDOW - now)}s."
        )
    _request_timestamps.append(now)


class YNABClient:
    """YNAB API client initialized from config dict."""

    def __init__(self, config: dict[str, Any]):
        self._config = config
        self._token = config.get("token", "")
        self._budget_id = config.get("budget_id", "last-used")
        configuration = ynab.Configuration(access_token=self._token)
        self._api_client = ynab.ApiClient(configuration)

    @property
    def budget_id(self) -> str:
        return self._budget_id

    def budgets_api(self) -> ynab.BudgetsApi:
        return ynab.BudgetsApi(self._api_client)

    def accounts_api(self) -> ynab.AccountsApi:
        return ynab.AccountsApi(self._api_client)

    def transactions_api(self) -> ynab.TransactionsApi:
        return ynab.TransactionsApi(self._api_client)

    def categories_api(self) -> ynab.CategoriesApi:
        return ynab.CategoriesApi(self._api_client)

    def payees_api(self) -> ynab.PayeesApi:
        return ynab.PayeesApi(self._api_client)

    @staticmethod
    async def run_sync(fn: Callable[..., T], *args, **kwargs) -> T:
        """Run a synchronous SDK call in a thread executor with rate limiting."""
        _check_rate_limit()
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, lambda: fn(*args, **kwargs))
