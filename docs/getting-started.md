# Getting Started

## Installation

```bash
pip install treasury-fiscal-api
```

With optional pandas support:

```bash
pip install "treasury-fiscal-api[pandas]"
```

## Your first request

```python
from core import TreasuryClient

client = TreasuryClient()

# Fetch the 10 most recent daily debt figures
debt = client.get_public_debt(limit=10)
for record in debt:
    print(f"{record.record_date}  ${record.tot_pub_debt_out_amt:,.0f}")
```

## Filtering results

```python
from core.filters import FilterBuilder

f = FilterBuilder().gte("record_date", "2024-01-01")
debt = client.get_all("debt_to_penny", filters=f, sort="-record_date")
```

## Iterating over all pages

```python
for page in client.iter_pages("auctions", page_size=1000):
    print(f"Page with {len(page.data)} records (total: {page.meta.total_count})")
```

## Using as a context manager

```python
with TreasuryClient() as client:
    rates = client.get_exchange_rates(country_currency="Japan-Yen", limit=4)
```

The session is automatically closed when the `with` block exits.
