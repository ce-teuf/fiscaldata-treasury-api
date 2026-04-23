"""Analyse Treasury auction bid-to-cover ratios by security term.

Usage::

    python examples/auction_analysis.py [YEAR]

Default year: 2024.
"""

import sys
from collections import defaultdict
from core import TreasuryClient
from core.filters import FilterBuilder

year = int(sys.argv[1]) if len(sys.argv) > 1 else 2024

client = TreasuryClient()

print(f"Fetching Note auctions for {year} …")
records = client.get_all(
    "auctions",
    filters=FilterBuilder()
    .eq("security_type", "Note")
    .gte("auction_date", f"{year}-01-01")
    .lte("auction_date", f"{year}-12-31"),
    sort="-auction_date",
    fields=[
        "auction_date",
        "security_term",
        "bid_to_cover_ratio",
        "high_investment_rate",
        "offering_amt",
    ],
    page_size=500,
)

stats: dict = defaultdict(list)
for r in records:
    btc = r.get("bid_to_cover_ratio")
    if btc and btc != "null":
        stats[r["security_term"]].append(float(btc))

print(f"\n  Auctions fetched : {len(records)}")
print(f"\n  Avg Bid-to-Cover ratio by term ({year}):\n")
print(f"  {'Term':<16}  {'Avg B/C':>8}  {'Min':>8}  {'Max':>8}  {'Count':>6}")
print(f"  {'-'*16}  {'-'*8}  {'-'*8}  {'-'*8}  {'-'*6}")
for term, ratios in sorted(stats.items()):
    avg = sum(ratios) / len(ratios)
    print(
        f"  {term:<16}  {avg:>8.3f}  {min(ratios):>8.3f}  {max(ratios):>8.3f}  {len(ratios):>6}"
    )
