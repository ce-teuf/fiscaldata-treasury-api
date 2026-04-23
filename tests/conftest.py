from unittest.mock import MagicMock

import pytest

from core import TreasuryClient

# ---------------------------------------------------------------------------
# Sample raw API payloads (strings match what the live API returns)
# ---------------------------------------------------------------------------

DEBT_PAYLOAD = {
    "data": [
        {
            "record_date": "2024-01-15",
            "debt_held_public_amt": "26900000000000.00",
            "intragov_hold_amt": "7000000000000.00",
            "tot_pub_debt_out_amt": "33900000000000.00",
            "src_line_nbr": "1",
            "record_fiscal_year": "2024",
            "record_fiscal_quarter": "1",
            "record_calendar_year": "2024",
            "record_calendar_quarter": "1",
            "record_calendar_month": "01",
            "record_calendar_day": "15",
        }
    ],
    "meta": {
        "count": 1,
        "labels": {
            "record_date": "Record Date",
            "tot_pub_debt_out_amt": "Total Public Debt Outstanding",
        },
        "dataTypes": {"record_date": "DATE", "tot_pub_debt_out_amt": "CURRENCY"},
        "dataFormats": {"record_date": "YYYY-MM-DD", "tot_pub_debt_out_amt": "$10.20"},
        "total-count": 8291,
        "total-pages": 83,
    },
    "links": {
        "self": "&page%5Bnumber%5D=1&page%5Bsize%5D=100",
        "first": "&page%5Bnumber%5D=1&page%5Bsize%5D=100",
        "prev": None,
        "next": None,
        "last": "&page%5Bnumber%5D=83&page%5Bsize%5D=100",
    },
}

AUCTION_PAYLOAD = {
    "data": [
        {
            "record_date": "2024-01-15",
            "cusip": "912796ZR9",
            "security_type": "Bill",
            "security_term": "4-Week",
            "auction_date": "2024-01-09",
            "issue_date": "2024-01-11",
            "maturity_date": "2024-02-08",
            "offering_amt": "70000000000",
            "total_accepted": "70000000000",
            "total_tendered": "198000000000",
            "bid_to_cover_ratio": "2.83",
            "high_investment_rate": "5.300",
            "high_discnt_rate": "5.260",
            "high_yield": "null",
            "int_rate": "null",
            "auction_format": "Single-Price",
            "reopening": "No",
            "callable": "No",
            "strippable": "No",
        }
    ],
    "meta": {
        "count": 1,
        "labels": {},
        "dataTypes": {},
        "dataFormats": {},
        "total-count": 10947,
        "total-pages": 10947,
    },
    "links": {
        "self": "",
        "first": "",
        "prev": None,
        "next": None,
        "last": "",
    },
}


def _mock_response(payload: dict, status: int = 200) -> MagicMock:
    m = MagicMock()
    m.status_code = status
    m.json.return_value = payload
    m.text = ""
    m.url = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/mock"
    return m


@pytest.fixture
def client() -> TreasuryClient:
    return TreasuryClient()


@pytest.fixture
def mock_debt_response() -> MagicMock:
    return _mock_response(DEBT_PAYLOAD)


@pytest.fixture
def mock_auction_response() -> MagicMock:
    return _mock_response(AUCTION_PAYLOAD)


@pytest.fixture
def mock_rate_limit() -> MagicMock:
    return _mock_response({}, status=429)


@pytest.fixture
def mock_not_found() -> MagicMock:
    return _mock_response({}, status=404)


@pytest.fixture
def mock_server_error() -> MagicMock:
    return _mock_response({}, status=500)
