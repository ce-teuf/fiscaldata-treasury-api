# Treasury Fiscal Data API Client

A professional Python client for the [U.S. Treasury Fiscal Data API](https://fiscaldata.treasury.gov/).

No API key required. Just install and query.

## Install

```bash
pip install treasury-fiscal-api
```

## Quickstart

```python
from core import TreasuryClient

with TreasuryClient() as client:
    debt = client.get_public_debt(limit=5)
    for record in debt:
        print(record.record_date, record.tot_pub_debt_out_amt)
```

## Why this library?

The Treasury Fiscal Data API is a rich, free source of U.S. government financial data — covering everything from daily public debt to quarterly exchange rates and auction results. This client wraps it cleanly so you can focus on analysis, not HTTP plumbing.
