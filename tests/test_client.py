from unittest.mock import patch

import pytest

from core import TreasuryClient, FilterBuilder
from core.exceptions import (
    InvalidEndpointError,
    NotFoundError,
    RateLimitError,
    ServerError,
)
from core.models import AuctionRecord, DebtRecord
from core.response import APIResponse


class TestGet:
    def test_returns_api_response(self, client, mock_debt_response):
        with patch.object(client._session, "get", return_value=mock_debt_response):
            resp = client.get("debt_to_penny")
        assert isinstance(resp, APIResponse)
        assert len(resp.data) == 1

    def test_meta_total_count(self, client, mock_debt_response):
        with patch.object(client._session, "get", return_value=mock_debt_response):
            resp = client.get("debt_to_penny")
        assert resp.meta.total_count == 8291
        assert resp.meta.total_pages == 83

    def test_links_no_next(self, client, mock_debt_response):
        with patch.object(client._session, "get", return_value=mock_debt_response):
            resp = client.get("debt_to_penny")
        assert not resp.links.has_next

    def test_raw_path_endpoint(self, client, mock_debt_response):
        with patch.object(client._session, "get", return_value=mock_debt_response):
            resp = client.get("/v2/accounting/od/debt_to_penny")
        assert isinstance(resp, APIResponse)

    def test_fields_list_joined(self, client, mock_debt_response):
        with patch.object(client._session, "get", return_value=mock_debt_response) as mock_get:
            client.get("debt_to_penny", fields=["record_date", "tot_pub_debt_out_amt"])
        call_kwargs = mock_get.call_args[1]
        assert call_kwargs["params"]["fields"] == "record_date,tot_pub_debt_out_amt"

    def test_filter_builder_stringified(self, client, mock_debt_response):
        f = FilterBuilder().gte("record_date", "2024-01-01")
        with patch.object(client._session, "get", return_value=mock_debt_response) as mock_get:
            client.get("debt_to_penny", filters=f)
        assert mock_get.call_args[1]["params"]["filter"] == "record_date:gte:2024-01-01"

    def test_sort_list_joined(self, client, mock_debt_response):
        with patch.object(client._session, "get", return_value=mock_debt_response) as mock_get:
            client.get("debt_to_penny", sort=["-record_date", "src_line_nbr"])
        assert mock_get.call_args[1]["params"]["sort"] == "-record_date,src_line_nbr"


class TestErrors:
    def test_invalid_endpoint_raises(self, client):
        with pytest.raises(InvalidEndpointError):
            client.get("not_a_real_endpoint")

    def test_rate_limit_raises(self, client, mock_rate_limit):
        with patch.object(client._session, "get", return_value=mock_rate_limit):
            with pytest.raises(RateLimitError):
                client.get("debt_to_penny")

    def test_not_found_raises(self, client, mock_not_found):
        with patch.object(client._session, "get", return_value=mock_not_found):
            with pytest.raises(NotFoundError):
                client.get("/v1/accounting/od/nonexistent")

    def test_server_error_raises(self, client, mock_server_error):
        with patch.object(client._session, "get", return_value=mock_server_error):
            with pytest.raises(ServerError):
                client.get("debt_to_penny")


class TestGetPublicDebt:
    def test_returns_debt_records(self, client, mock_debt_response):
        with patch.object(client._session, "get", return_value=mock_debt_response):
            records = client.get_public_debt(limit=1)
        assert len(records) == 1
        assert isinstance(records[0], DebtRecord)

    def test_total_debt_value(self, client, mock_debt_response):
        with patch.object(client._session, "get", return_value=mock_debt_response):
            records = client.get_public_debt()
        assert records[0].tot_pub_debt_out_amt == pytest.approx(33_900_000_000_000.0)

    def test_date_parsed(self, client, mock_debt_response):
        from datetime import date
        with patch.object(client._session, "get", return_value=mock_debt_response):
            records = client.get_public_debt()
        assert records[0].record_date == date(2024, 1, 15)

    def test_date_filter_applied(self, client, mock_debt_response):
        with patch.object(client._session, "get", return_value=mock_debt_response) as mock_get:
            client.get_public_debt(start_date="2024-01-01", end_date="2024-12-31")
        params = mock_get.call_args[1]["params"]
        assert "record_date:gte:2024-01-01" in params["filter"]
        assert "record_date:lte:2024-12-31" in params["filter"]


class TestGetAuctions:
    def test_returns_auction_records(self, client, mock_auction_response):
        with patch.object(client._session, "get", return_value=mock_auction_response):
            auctions = client.get_auctions(limit=1)
        assert len(auctions) == 1
        assert isinstance(auctions[0], AuctionRecord)

    def test_null_int_rate_becomes_none(self, client, mock_auction_response):
        with patch.object(client._session, "get", return_value=mock_auction_response):
            auctions = client.get_auctions()
        assert auctions[0].int_rate is None
        assert auctions[0].high_yield is None

    def test_bid_to_cover_coerced(self, client, mock_auction_response):
        with patch.object(client._session, "get", return_value=mock_auction_response):
            auctions = client.get_auctions()
        assert auctions[0].bid_to_cover_ratio == pytest.approx(2.83)

    def test_security_type_filter(self, client, mock_auction_response):
        with patch.object(client._session, "get", return_value=mock_auction_response) as mock_get:
            client.get_auctions(security_type="Bill")
        params = mock_get.call_args[1]["params"]
        assert "security_type:eq:Bill" in params["filter"]


class TestPagination:
    def test_iter_pages_single_page(self, client, mock_debt_response):
        with patch.object(client._session, "get", return_value=mock_debt_response):
            pages = list(client.iter_pages("debt_to_penny"))
        assert len(pages) == 1

    def test_get_all_flat_list(self, client, mock_debt_response):
        with patch.object(client._session, "get", return_value=mock_debt_response):
            data = client.get_all("debt_to_penny")
        assert isinstance(data, list)
        assert isinstance(data[0], dict)

    def test_get_all_limit(self, client, mock_debt_response):
        with patch.object(client._session, "get", return_value=mock_debt_response):
            data = client.get_all("debt_to_penny", limit=1)
        assert len(data) <= 1


class TestMisc:
    def test_list_endpoints_contains_keys(self):
        endpoints = TreasuryClient.list_endpoints()
        for key in ("debt_to_penny", "auctions", "exchange_rates", "avg_interest_rates"):
            assert key in endpoints

    def test_context_manager(self, mock_debt_response):
        with TreasuryClient() as client:
            with patch.object(client._session, "get", return_value=mock_debt_response):
                resp = client.get("debt_to_penny")
        assert isinstance(resp, APIResponse)

    def test_to_dataframe(self, client, mock_debt_response):
        pytest.importorskip("pandas")
        with patch.object(client._session, "get", return_value=mock_debt_response):
            resp = client.get("debt_to_penny")
        df = resp.to_dataframe()
        assert len(df) == 1
        assert "record_date" in df.columns
