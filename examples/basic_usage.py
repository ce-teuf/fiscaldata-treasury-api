"""Basic usage — run with: python examples/basic_usage.py"""

from core import TreasuryClient

client = TreasuryClient()

# ── Public Debt ────────────────────────────────────────────────────────────
print("=== U.S. Public Debt (last 5 records) ===")
debt = client.get_public_debt(limit=5)
for r in debt:
    total = r.tot_pub_debt_out_amt or 0
    print(f"  {r.record_date}  ${total:>20,.0f}")

# ── Treasury Auctions ──────────────────────────────────────────────────────
print("\n=== Recent T-Bill Auctions ===")
auctions = client.get_auctions(security_type="Bill", limit=5)
for a in auctions:
    rate = f"{a.high_investment_rate:.3f}%" if a.high_investment_rate else "n/a"
    print(f"  {a.auction_date}  {a.security_term:<10}  rate={rate}  b/c={a.bid_to_cover_ratio}")

# ── Exchange Rates ─────────────────────────────────────────────────────────
print("\n=== EUR Exchange Rates (last 5 quarters) ===")
rates = client.get_exchange_rates(country_currency="Euro Zone-Euro", limit=5)
for r in rates:
    print(f"  {r.record_date}  1 USD = {r.exchange_rate} EUR")

# ── Average Interest Rates ─────────────────────────────────────────────────
print("\n=== Avg Interest Rates — Marketable Securities (last 5) ===")
ir = client.get_avg_interest_rates(security_type="Marketable", limit=5)
for r in ir:
    rate = f"{r.avg_interest_rate_amt:.3f}%" if r.avg_interest_rate_amt else "n/a"
    print(f"  {r.record_date}  {r.security_desc:<30}  {rate}")
