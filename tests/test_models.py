from datetime import date

import pytest

from core.models import (
    AuctionRecord,
    DebtRecord,
    ExchangeRateRecord,
    InterestRateRecord,
    SavingsBondsRecord,
)


class TestDebtRecord:
    def test_basic_parsing(self):
        r = DebtRecord(
            record_date="2024-01-15",
            tot_pub_debt_out_amt="33900000000000.00",
        )
        assert r.record_date == date(2024, 1, 15)
        assert r.tot_pub_debt_out_amt == pytest.approx(33_900_000_000_000.0)

    def test_null_string_becomes_none(self):
        r = DebtRecord(
            record_date="2024-01-15",
            debt_held_public_amt="null",
            intragov_hold_amt="null",
            tot_pub_debt_out_amt="33900000000000.00",
        )
        assert r.debt_held_public_amt is None
        assert r.intragov_hold_amt is None

    def test_integer_fields_coerced(self):
        r = DebtRecord(
            record_date="2024-01-15",
            record_fiscal_year="2024",
            record_calendar_month="01",
        )
        assert r.record_fiscal_year == 2024
        assert r.record_calendar_month == 1


class TestAuctionRecord:
    BASE = {
        "record_date": "2024-01-15",
        "cusip": "912796ZR9",
        "security_type": "Bill",
        "security_term": "4-Week",
    }

    def test_null_int_rate(self):
        r = AuctionRecord(**self.BASE, int_rate="null")
        assert r.int_rate is None

    def test_float_coercion(self):
        r = AuctionRecord(**self.BASE, bid_to_cover_ratio="2.83", offering_amt="70000000000")
        assert r.bid_to_cover_ratio == pytest.approx(2.83)
        assert r.offering_amt == pytest.approx(70_000_000_000.0)

    def test_date_fields_parsed(self):
        r = AuctionRecord(
            **self.BASE,
            auction_date="2024-01-09",
            maturity_date="2024-02-08",
        )
        assert r.auction_date == date(2024, 1, 9)
        assert r.maturity_date == date(2024, 2, 8)

    def test_extra_fields_allowed(self):
        r = AuctionRecord(**self.BASE, unknown_future_field="value")
        assert r.model_extra.get("unknown_future_field") == "value"


class TestExchangeRateRecord:
    def test_float_rate(self):
        r = ExchangeRateRecord(
            record_date="2024-01-01",
            country_currency_desc="Euro Zone-Euro",
            exchange_rate="1.105",
        )
        assert r.exchange_rate == pytest.approx(1.105)
        assert r.record_date == date(2024, 1, 1)

    def test_optional_fields_default_none(self):
        r = ExchangeRateRecord(
            record_date="2024-01-01",
            country_currency_desc="Euro Zone-Euro",
            exchange_rate="1.1",
        )
        assert r.country is None
        assert r.currency is None


class TestInterestRateRecord:
    def test_basic(self):
        r = InterestRateRecord(
            record_date="2024-01-31",
            security_type_desc="Marketable",
            security_desc="Treasury Bills",
            avg_interest_rate_amt="5.123",
        )
        assert r.avg_interest_rate_amt == pytest.approx(5.123)

    def test_null_rate(self):
        r = InterestRateRecord(
            record_date="2024-01-31",
            security_type_desc="Marketable",
            security_desc="Treasury Bills",
            avg_interest_rate_amt="null",
        )
        assert r.avg_interest_rate_amt is None


class TestSavingsBondsRecord:
    def test_counts_coerced(self):
        r = SavingsBondsRecord(
            record_date="2024-01-31",
            series_cd="EE",
            series_desc="Series EE",
            bonds_issued_cnt="12345",
            bonds_redeemed_cnt="6789",
        )
        assert r.bonds_issued_cnt == 12345
        assert r.bonds_redeemed_cnt == 6789
