"""Compare quarterly exchange rates for major currencies.

Usage::

    python examples/exchange_rates.py

Prints the last four quarters for a selection of currencies.
"""

from core import TreasuryClient
from core.filters import FilterBuilder

CURRENCIES = [
    "Euro Zone-Euro",
    "Japan-Yen",
    "United Kingdom-Pound",
    "Canada-Dollar",
    "Switzerland-Franc",
    "China-Renminbi",
]

client = TreasuryClient()

print("Treasury Reporting Rates of Exchange — last 4 quarters\n")

for currency in CURRENCIES:
    rates = client.get_exchange_rates(country_currency=currency, limit=4)
    if not rates:
        continue
    name = rates[0].country_currency_desc
    print(f"  {name}")
    for r in rates:
        print(f"    {r.record_date}  {r.exchange_rate}")
    print()
