class TreasuryAPIError(Exception):
    """Base exception for all Treasury Fiscal Data API errors."""


class InvalidEndpointError(TreasuryAPIError):
    def __init__(self, endpoint: str) -> None:
        super().__init__(
            f"Unknown endpoint '{endpoint}'. "
            "Use TreasuryClient.list_endpoints() to see available endpoints."
        )
        self.endpoint = endpoint


class InvalidParameterError(TreasuryAPIError):
    """Raised when a request parameter is malformed or rejected by the API."""


class RateLimitError(TreasuryAPIError):
    """Raised when the API rate limit is exceeded (HTTP 429)."""


class NotFoundError(TreasuryAPIError):
    """Raised when the requested resource does not exist (HTTP 404)."""


class ServerError(TreasuryAPIError):
    """Raised on server-side errors (HTTP 5xx)."""
