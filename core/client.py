from __future__ import annotations

import logging
from typing import Any, Dict, Generator, List, Optional, Union

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .endpoints import ENDPOINTS, EndpointInfo
from .exceptions import (
    InvalidEndpointError,
    InvalidParameterError,
    NotFoundError,
    RateLimitError,
    ServerError,
    TreasuryAPIError,
)
from .filters import FilterBuilder
from .models import (
    AuctionRecord,
    DebtRecord,
    DtsOperatingCashRecord,
    ExchangeRateRecord,
    InterestExpenseRecord,
    InterestRateRecord,
    SavingsBondsRecord,
    TopByStateRecord,
)
from .response import APIResponse

logger = logging.getLogger(__name__)

_BASE_URL = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service"
_USER_AGENT = "fiscaldata-treasury-api/0.1.0 (+https://github.com/user/fiscaldata-treasury-api)"


class TreasuryClient:
    """Client for the U.S. Treasury Fiscal Data API.

    Args:
        timeout: Request timeout in seconds.
        max_retries: Number of automatic retries on server errors (5xx).
        backoff_factor: Exponential backoff multiplier between retries.

    Example::

        from core import TreasuryClient

        with TreasuryClient() as client:
            debt = client.get_public_debt(limit=10)
            for record in debt:
                print(record.record_date, record.tot_pub_debt_out_amt)
    """

    BASE_URL = _BASE_URL

    def __init__(
        self,
        timeout: int = 30,
        max_retries: int = 3,
        backoff_factor: float = 0.5,
    ) -> None:
        self.timeout = timeout
        self._session = self._make_session(max_retries, backoff_factor)

    # ── Internal helpers ───────────────────────────────────────────────────

    def _make_session(self, max_retries: int, backoff_factor: float) -> requests.Session:
        session = requests.Session()
        retry = Retry(
            total=max_retries,
            backoff_factor=backoff_factor,
            status_forcelist=[500, 502, 503, 504],
            allowed_methods=["GET"],
            raise_on_status=False,
        )
        adapter = HTTPAdapter(max_retries=retry)
        session.mount("https://", adapter)
        session.headers.update({"User-Agent": _USER_AGENT, "Accept": "application/json"})
        return session

    def _resolve_url(self, endpoint: str) -> str:
        if endpoint.startswith("/"):
            return f"{self.BASE_URL}{endpoint}"
        if endpoint in ENDPOINTS:
            return f"{self.BASE_URL}{ENDPOINTS[endpoint].path}"
        raise InvalidEndpointError(endpoint)

    def _build_params(
        self,
        fields: Optional[Union[str, List[str]]],
        filters: Optional[Union[str, FilterBuilder]],
        sort: Optional[Union[str, List[str]]],
        page_number: int,
        page_size: int,
    ) -> Dict[str, Any]:
        params: Dict[str, Any] = {
            "page[number]": page_number,
            "page[size]": min(page_size, 10_000),
        }
        if fields is not None:
            params["fields"] = ",".join(fields) if isinstance(fields, list) else fields
        if filters is not None:
            params["filter"] = str(filters)
        if sort is not None:
            params["sort"] = ",".join(sort) if isinstance(sort, list) else sort
        return params

    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        if response.status_code == 200:
            return response.json()
        if response.status_code == 400:
            raise InvalidParameterError(response.text)
        if response.status_code == 404:
            raise NotFoundError(f"Endpoint not found: {response.url}")
        if response.status_code == 429:
            raise RateLimitError("API rate limit exceeded. Slow down requests or add delays.")
        if response.status_code >= 500:
            raise ServerError(f"Server error {response.status_code}: {response.text}")
        raise TreasuryAPIError(f"Unexpected HTTP {response.status_code}: {response.text}")

    # ── Core generic methods ───────────────────────────────────────────────

    def get(
        self,
        endpoint: str,
        *,
        fields: Optional[Union[str, List[str]]] = None,
        filters: Optional[Union[str, FilterBuilder]] = None,
        sort: Optional[Union[str, List[str]]] = None,
        page_number: int = 1,
        page_size: int = 100,
    ) -> APIResponse:
        """Fetch a single page from *endpoint*.

        Args:
            endpoint: A named key (e.g. ``"debt_to_penny"``) or a raw API
                path (e.g. ``"/v2/accounting/od/debt_to_penny"``).
            fields: Field name(s) to include in the response.
            filters: A :class:`FilterBuilder` or a raw filter string.
            sort: Field name(s) to sort by. Prefix with ``-`` for descending.
            page_number: 1-based page index.
            page_size: Records per page (max 10 000).

        Returns:
            An :class:`~core.response.APIResponse` containing data, meta, and links.
        """
        url = self._resolve_url(endpoint)
        params = self._build_params(fields, filters, sort, page_number, page_size)
        logger.debug("GET %s  params=%s", url, params)
        raw = self._session.get(url, params=params, timeout=self.timeout)
        return APIResponse.from_dict(self._handle_response(raw))

    def iter_pages(
        self,
        endpoint: str,
        *,
        fields: Optional[Union[str, List[str]]] = None,
        filters: Optional[Union[str, FilterBuilder]] = None,
        sort: Optional[Union[str, List[str]]] = None,
        page_size: int = 1_000,
    ) -> Generator[APIResponse, None, None]:
        """Lazily iterate over all pages of results.

        Example::

            for page in client.iter_pages("auctions", page_size=1000):
                process(page.data)
        """
        page = 1
        while True:
            response = self.get(
                endpoint,
                fields=fields,
                filters=filters,
                sort=sort,
                page_number=page,
                page_size=page_size,
            )
            yield response
            if not response.links.has_next:
                break
            page += 1

    def get_all(
        self,
        endpoint: str,
        *,
        fields: Optional[Union[str, List[str]]] = None,
        filters: Optional[Union[str, FilterBuilder]] = None,
        sort: Optional[Union[str, List[str]]] = None,
        page_size: int = 1_000,
        limit: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Collect **all** records across pages into a flat list.

        Args:
            limit: Stop early after collecting this many records.

        Returns:
            A list of raw record dicts.
        """
        results: List[Dict[str, Any]] = []
        for page in self.iter_pages(
            endpoint, fields=fields, filters=filters, sort=sort, page_size=page_size
        ):
            results.extend(page.data)
            if limit is not None and len(results) >= limit:
                return results[:limit]
        return results

    @staticmethod
    def list_endpoints() -> Dict[str, EndpointInfo]:
        """Return all registered endpoint names and their metadata."""
        return dict(ENDPOINTS)

    # ── Typed convenience methods ──────────────────────────────────────────

    def get_public_debt(
        self,
        *,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: int = 100,
    ) -> List[DebtRecord]:
        """Fetch daily U.S. public debt records, newest first.

        Args:
            start_date: Earliest record date (``YYYY-MM-DD``).
            end_date: Latest record date (``YYYY-MM-DD``).
            limit: Maximum number of records to return.
        """
        f = FilterBuilder()
        if start_date:
            f.gte("record_date", start_date)
        if end_date:
            f.lte("record_date", end_date)
        resp = self.get(
            "debt_to_penny",
            filters=f if f else None,
            sort="-record_date",
            page_size=limit,
        )
        return [DebtRecord(**r) for r in resp.data]

    def get_avg_interest_rates(
        self,
        *,
        security_type: Optional[str] = None,
        start_date: Optional[str] = None,
        limit: int = 100,
    ) -> List[InterestRateRecord]:
        """Fetch average interest rates on Treasury securities.

        Args:
            security_type: Filter by security type description
                (e.g. ``"Marketable"``).
            start_date: Earliest record date (``YYYY-MM-DD``).
            limit: Maximum number of records to return.
        """
        f = FilterBuilder()
        if security_type:
            f.eq("security_type_desc", security_type)
        if start_date:
            f.gte("record_date", start_date)
        resp = self.get(
            "avg_interest_rates",
            filters=f if f else None,
            sort="-record_date",
            page_size=limit,
        )
        return [InterestRateRecord(**r) for r in resp.data]

    def get_auctions(
        self,
        *,
        security_type: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: int = 100,
    ) -> List[AuctionRecord]:
        """Fetch Treasury security auction results.

        Args:
            security_type: ``"Bill"``, ``"Note"``, ``"Bond"``, ``"TIPS"``,
                or ``"FRN"``.
            start_date: Earliest auction date (``YYYY-MM-DD``).
            end_date: Latest auction date (``YYYY-MM-DD``).
            limit: Maximum number of records to return.
        """
        f = FilterBuilder()
        if security_type:
            f.eq("security_type", security_type)
        if start_date:
            f.gte("auction_date", start_date)
        if end_date:
            f.lte("auction_date", end_date)
        resp = self.get(
            "auctions",
            filters=f if f else None,
            sort="-auction_date",
            page_size=limit,
        )
        return [AuctionRecord(**r) for r in resp.data]

    def get_exchange_rates(
        self,
        *,
        country_currency: Optional[str] = None,
        start_date: Optional[str] = None,
        limit: int = 100,
    ) -> List[ExchangeRateRecord]:
        """Fetch Treasury Reporting Rates of Exchange.

        Args:
            country_currency: Description such as ``"Euro Zone-Euro"`` or
                ``"Japan-Yen"``.
            start_date: Earliest record date (``YYYY-MM-DD``).
            limit: Maximum number of records to return.
        """
        f = FilterBuilder()
        if country_currency:
            f.eq("country_currency_desc", country_currency)
        if start_date:
            f.gte("record_date", start_date)
        resp = self.get(
            "exchange_rates",
            filters=f if f else None,
            sort="-record_date",
            page_size=limit,
        )
        return [ExchangeRateRecord(**r) for r in resp.data]

    def get_interest_expense(
        self,
        *,
        start_date: Optional[str] = None,
        limit: int = 100,
    ) -> List[InterestExpenseRecord]:
        """Fetch monthly interest expense on the national debt.

        Args:
            start_date: Earliest record date (``YYYY-MM-DD``).
            limit: Maximum number of records to return.
        """
        f = FilterBuilder()
        if start_date:
            f.gte("record_date", start_date)
        resp = self.get(
            "interest_expense",
            filters=f if f else None,
            sort="-record_date",
            page_size=limit,
        )
        return [InterestExpenseRecord(**r) for r in resp.data]

    def get_savings_bonds(
        self,
        *,
        series: Optional[str] = None,
        limit: int = 100,
    ) -> List[SavingsBondsRecord]:
        """Fetch U.S. Savings Bonds issuance and redemption activity.

        Args:
            series: Bond series code (e.g. ``"EE"``, ``"I"``).
            limit: Maximum number of records to return.
        """
        f = FilterBuilder()
        if series:
            f.eq("series_cd", series)
        resp = self.get(
            "savings_bonds",
            filters=f if f else None,
            sort="-record_date",
            page_size=limit,
        )
        return [SavingsBondsRecord(**r) for r in resp.data]

    def get_dts_operating_cash(
        self,
        *,
        start_date: Optional[str] = None,
        account_type: Optional[str] = None,
        limit: int = 100,
    ) -> List[DtsOperatingCashRecord]:
        """Fetch daily operating cash deposits and withdrawals.

        Args:
            start_date: Earliest record date (``YYYY-MM-DD``).
            account_type: Filter by account type category.
            limit: Maximum number of records to return.
        """
        f = FilterBuilder()
        if start_date:
            f.gte("record_date", start_date)
        if account_type:
            f.eq("account_type", account_type)
        resp = self.get(
            "dts_operating_cash",
            filters=f if f else None,
            sort="-record_date",
            page_size=limit,
        )
        return [DtsOperatingCashRecord(**r) for r in resp.data]

    def get_top_collections_by_state(
        self,
        *,
        state: Optional[str] = None,
        limit: int = 100,
    ) -> List[TopByStateRecord]:
        """Fetch Treasury Offset Program collections by state.

        Args:
            state: Two-letter state code (e.g. ``"CA"``, ``"TX"``).
            limit: Maximum number of records to return.
        """
        f = FilterBuilder()
        if state:
            f.eq("state_cd", state)
        resp = self.get(
            "top_by_state",
            filters=f if f else None,
            sort="-record_date",
            page_size=limit,
        )
        return [TopByStateRecord(**r) for r in resp.data]

    # ── Context manager ────────────────────────────────────────────────────

    def close(self) -> None:
        """Close the underlying HTTP session."""
        self._session.close()

    def __enter__(self) -> TreasuryClient:
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()
