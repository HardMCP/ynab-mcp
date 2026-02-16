"""Abstract base for budget clients."""

from abc import ABC, abstractmethod


class BudgetClient(ABC):
    """Abstract budget client interface for future extensibility."""

    @property
    @abstractmethod
    def provider_name(self) -> str: ...

    @property
    @abstractmethod
    def budget_id(self) -> str: ...
