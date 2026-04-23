"""Analyse U.S. public debt growth over a chosen calendar year.

Usage::

    python examples/debt_analysis.py [YEAR]

Default year: 2023.
"""

import sys
from core import TreasuryClient
from core.filters import FilterBuilder

year = int(sys.argv[1]) if len(sys.argv) > 1 else 2023

client = TreasuryClient()

print(f"Fetching daily debt records for {year} …")
records = client.get_all(
    "debt_to_penny",
    filters=FilterBuilder()
    .gte("record_date", f"{year}-01-01")
    .lte("record_date", f"{year}-12-31"),
    sort="record_date",
    fields=["record_date", "tot_pub_debt_out_amt"],
    page_size=1000,
)

amounts = [
    float(r["tot_pub_debt_out_amt"])
    for r in records
    if r.get("tot_pub_debt_out_amt") not in (None, "null")
]

if not amounts:
    print("No data found.")
    sys.exit(1)

start, end = amounts[0], amounts[-1]
change = end - start
pct = change / start * 100

print(f"\n  Records  : {len(records):,}")
print(f"  Start    : ${start:>25,.0f}")
print(f"  End      : ${end:>25,.0f}")
print(f"  Change   : ${change:>+25,.0f}  ({pct:+.2f}%)")

# Monthly summary
monthly: dict = {}
for r in records:
    if r.get("tot_pub_debt_out_amt") in (None, "null"):
        continue
    month = r["record_date"][:7]
    monthly[month] = float(r["tot_pub_debt_out_amt"])

print(f"\n  End-of-month debt ({year}):")
for month, amt in sorted(monthly.items()):
    print(f"    {month}  ${amt:>25,.0f}")
