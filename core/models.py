from __future__ import annotations

from datetime import date
from typing import Any, Dict, Optional

from pydantic import BaseModel, ConfigDict, model_validator


class BaseRecord(BaseModel):
    """Pydantic base for all API records.

    Converts the API's ``"null"`` string sentinel to Python ``None`` before
    validation, so every typed field coerces correctly.
    """

    model_config = ConfigDict(populate_by_name=True, extra="allow")

    @model_validator(mode="before")
    @classmethod
    def _sanitize_nulls(cls, values: Any) -> Any:
        if isinstance(values, dict):
            return {k: (None if v == "null" else v) for k, v in values.items()}
        return values


# ── v2 datasets ───────────────────────────────────────────────────────────────

class DebtRecord(BaseRecord):
    """Daily U.S. public debt outstanding (``debt_to_penny``)."""

    record_date: date
    debt_held_public_amt: Optional[float] = None
    intragov_hold_amt: Optional[float] = None
    tot_pub_debt_out_amt: Optional[float] = None
    record_fiscal_year: Optional[int] = None
    record_fiscal_quarter: Optional[int] = None
    record_calendar_year: Optional[int] = None
    record_calendar_quarter: Optional[int] = None
    record_calendar_month: Optional[int] = None
    record_calendar_day: Optional[int] = None


class InterestRateRecord(BaseRecord):
    """Average interest rate on a Treasury security type (``avg_interest_rates``)."""

    record_date: date
    security_type_desc: str
    security_desc: str
    avg_interest_rate_amt: Optional[float] = None
    src_line_nbr: Optional[int] = None
    record_fiscal_year: Optional[int] = None
    record_fiscal_quarter: Optional[int] = None
    record_calendar_year: Optional[int] = None
    record_calendar_quarter: Optional[int] = None
    record_calendar_month: Optional[int] = None
    record_calendar_day: Optional[int] = None


class InterestExpenseRecord(BaseRecord):
    """Monthly interest expense on the U.S. national debt (``interest_expense``)."""

    record_date: date
    expense_catg_desc: Optional[str] = None
    expense_group_desc: Optional[str] = None
    expense_type_desc: Optional[str] = None
    month_expense_amt: Optional[float] = None


# ── v1 datasets ───────────────────────────────────────────────────────────────

class AuctionRecord(BaseRecord):
    """Single Treasury security auction result (``auctions``)."""

    record_date: date
    cusip: str
    security_type: str
    security_term: str
    auction_date: Optional[date] = None
    issue_date: Optional[date] = None
    maturity_date: Optional[date] = None
    offering_amt: Optional[float] = None
    total_accepted: Optional[float] = None
    total_tendered: Optional[float] = None
    bid_to_cover_ratio: Optional[float] = None
    high_investment_rate: Optional[float] = None
    high_discnt_rate: Optional[float] = None
    high_yield: Optional[float] = None
    int_rate: Optional[float] = None
    auction_format: Optional[str] = None
    reopening: Optional[str] = None
    callable: Optional[str] = None
    strippable: Optional[str] = None


class ExchangeRateRecord(BaseRecord):
    """Quarterly Treasury Reporting Rate of Exchange (``exchange_rates``)."""

    record_date: date
    country: Optional[str] = None
    currency: Optional[str] = None
    country_currency_desc: str
    exchange_rate: float
    effective_date: Optional[date] = None
    record_fiscal_year: Optional[int] = None
    record_fiscal_quarter: Optional[int] = None
    record_calendar_year: Optional[int] = None
    record_calendar_quarter: Optional[int] = None
    record_calendar_month: Optional[int] = None
    record_calendar_day: Optional[int] = None


class SavingsBondsRecord(BaseRecord):
    """Monthly U.S. Savings Bonds issuance/redemption activity (``savings_bonds``)."""

    record_date: date
    series_cd: str
    series_desc: str
    bonds_issued_cnt: Optional[int] = None
    bonds_redeemed_cnt: Optional[int] = None


class DtsOperatingCashRecord(BaseRecord):
    """Daily Treasury cash deposits and withdrawals (``dts_operating_cash``)."""

    record_date: date
    account_type: Optional[str] = None
    transaction_type: Optional[str] = None
    transaction_catg: Optional[str] = None
    transaction_catg_desc: Optional[str] = None
    transaction_today_amt: Optional[float] = None
    transaction_mtd_amt: Optional[float] = None
    transaction_fytd_amt: Optional[float] = None
    record_fiscal_year: Optional[int] = None
    record_calendar_year: Optional[int] = None
    record_calendar_month: Optional[int] = None
    record_calendar_day: Optional[int] = None


class TopByStateRecord(BaseRecord):
    """Treasury Offset Program collection by state (``top_by_state``)."""

    record_date: date
    state_nm: str
    state_cd: str
    program_desc: str
    program_id: Optional[str] = None
    is_program_participation: Optional[str] = None
    is_complete_year: Optional[str] = None
    total_amt: Optional[float] = None
    record_fiscal_year: Optional[int] = None
    record_calendar_year: Optional[int] = None
    record_calendar_month: Optional[int] = None
    record_calendar_day: Optional[int] = None
