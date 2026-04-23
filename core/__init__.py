"""treasury-fiscal-api — Python client for the U.S. Treasury Fiscal Data API."""

from .client import TreasuryClient
from .exceptions import (
    InvalidEndpointError,
    InvalidParameterError,
    NotFoundError,
    RateLimitError,
    ServerError,
    TreasuryAPIError,
)
from .filters import FilterBuilder
from .response import APIResponse
from . import models

__all__ = [
    "TreasuryClient",
    "FilterBuilder",
    "APIResponse",
    "models",
    "TreasuryAPIError",
    "InvalidEndpointError",
    "InvalidParameterError",
    "RateLimitError",
    "NotFoundError",
    "ServerError",
]

__version__ = "0.1.2"
