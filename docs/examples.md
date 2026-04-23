# Examples

## Public Debt Analysis

```python
from core import TreasuryClient
from core.filters import FilterBuilder

client = TreasuryClient()

records = client.get_all(
    "debt_to_penny",
    filters=FilterBuilder()
        .gte("record_date", "2023-01-01")
        .lte("record_date", "2023-12-31"),
    sort="record_date",
    fields=["record_date", "tot_pub_debt_out_amt"],
    page_size=1000,
)

amounts = [
    float(r["tot_pub_debt_out_amt"])
    for r in records
    if r["tot_pub_debt_out_amt"] not in (None, "null")
]

start, end = amounts[0], amounts[-1]
print(f"2023 debt growth: ${end - start:+,.0f} ({(end - start) / start * 100:+.2f}%)")
```

## Auction Bid-to-Cover Analysis

```python
from collections import defaultdict
from core import TreasuryClient
from core.filters import FilterBuilder

client = TreasuryClient()

records = client.get_all(
    "auctions",
    filters=FilterBuilder()
        .eq("security_type", "Note")
        .gte("auction_date", "2024-01-01"),
    fields=["security_term", "bid_to_cover_ratio"],
    page_size=500,
)

stats = defaultdict(list)
for r in records:
    btc = r.get("bid_to_cover_ratio")
    if btc and btc != "null":
        stats[r["security_term"]].append(float(btc))

for term, ratios in sorted(stats.items()):
    avg = sum(ratios) / len(ratios)
    print(f"{term:<16}  avg B/C = {avg:.3f}")
```

## Exchange Rate Comparison

```python
from core import TreasuryClient

client = TreasuryClient()

currencies = ["Euro Zone-Euro", "Japan-Yen", "United Kingdom-Pound"]
for currency in currencies:
    rates = client.get_exchange_rates(country_currency=currency, limit=1)
    if rates:
        r = rates[0]
        print(f"{r.country_currency_desc:<30}  {r.exchange_rate}  ({r.record_date})")
```

## pandas Export

```python
from core import TreasuryClient

client = TreasuryClient()
response = client.get("debt_to_penny", page_size=365, sort="-record_date")
df = response.to_dataframe()
df["tot_pub_debt_out_amt"] = df["tot_pub_debt_out_amt"].replace("null", None).astype(float)
df["record_date"] = df["record_date"].astype("datetime64[ns]")
print(df.describe())
```
