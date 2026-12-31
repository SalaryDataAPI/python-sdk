"""The official Python client for the Salary Data API (https://salarydataapi.com).

Median, mean and hourly pay by occupation, area, industry, age, sex and schooling in more than 60 countries, with
comparisons, pay gaps, exchange rates and consumer prices.

>>> from salarydataapi import Client
>>> salary = Client("...")
>>> for row in salary.pay.headline().items():
...     print(row["country"], row["value"], row["currency"], row["name"])
"""

from ._client import BASE_URL, AsyncClient, Client
from ._errors import (
    APIError,
    AuthenticationError,
    ConnectionError,
    NotFoundError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
    SalaryDataAPIError,
    UpgradeRequiredError,
    ValidationError,
)
from ._response import AsyncResponse, RateLimit, Response
from ._version import __version__

__all__ = [
    "Client",
    "AsyncClient",
    "Response",
    "AsyncResponse",
    "RateLimit",
    "BASE_URL",
    "SalaryDataAPIError",
    "ConnectionError",
    "APIError",
    "AuthenticationError",
    "UpgradeRequiredError",
    "NotFoundError",
    "ValidationError",
    "RateLimitError",
    "QuotaExceededError",
    "ServerError",
    "__version__",
]
