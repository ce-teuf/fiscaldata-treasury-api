from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class EndpointInfo:
    path: str
    description: str
    version: str


ENDPOINTS: Dict[str, EndpointInfo] = {
    "debt_to_penny": EndpointInfo(
        path="/v2/accounting/od/debt_to_penny",
        description="Daily U.S. public debt outstanding (Debt to the Penny).",
        version="v2",
    ),
    "avg_interest_rates": EndpointInfo(
        path="/v2/accounting/od/avg_interest_rates",
        description="Average interest rates on U.S. Treasury securities.",
        version="v2",
    ),
    "interest_expense": EndpointInfo(
        path="/v2/accounting/od/interest_expense",
        description="Monthly interest expense on the U.S. national debt.",
        version="v2",
    ),
    "auctions": EndpointInfo(
        path="/v1/accounting/od/auctions_query",
        description="U.S. Treasury security auction results (Bills, Notes, Bonds, TIPS, FRNs).",
        version="v1",
    ),
    "exchange_rates": EndpointInfo(
        path="/v1/accounting/od/rates_of_exchange",
        description="Treasury Reporting Rates of Exchange (quarterly).",
        version="v1",
    ),
    "savings_bonds": EndpointInfo(
        path="/v1/accounting/od/savings_bonds_report",
        description="U.S. Savings Bonds issuances and redemptions by series.",
        version="v1",
    ),
    "mts_receipts_outlays": EndpointInfo(
        path="/v1/accounting/mts/mts_table_1",
        description="Monthly Treasury Statement: Summary of Receipts, Outlays, and Surplus/Deficit.",
        version="v1",
    ),
    "mts_outlays_by_agency": EndpointInfo(
        path="/v1/accounting/mts/mts_table_5",
        description="Monthly Treasury Statement: Outlays of the U.S. Government by Agency.",
        version="v1",
    ),
    "mts_budget_comparison": EndpointInfo(
        path="/v1/accounting/mts/mts_table_9",
        description="Monthly Treasury Statement: Budget Receipts and Outlays Comparison.",
        version="v1",
    ),
    "dts_operating_cash": EndpointInfo(
        path="/v1/accounting/dts/deposits_withdrawals_operating_cash",
        description="Daily Treasury Statement: Deposits and Withdrawals of Operating Cash.",
        version="v1",
    ),
    "top_by_state": EndpointInfo(
        path="/v1/debt/top/top_state",
        description="Treasury Offset Program: debt collections by state.",
        version="v1",
    ),
    "top_federal": EndpointInfo(
        path="/v1/debt/top/top_federal",
        description="Treasury Offset Program: federal agency payment offsets.",
        version="v1",
    ),
}
