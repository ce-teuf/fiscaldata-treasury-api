"""Export API data to a pandas DataFrame (requires: pip install pandas).

Usage::

    python examples/pandas_export.py
"""

from core import TreasuryClient
from core.filters import FilterBuilder

client = TreasuryClient()

# Fetch 200 records of public debt and convert to DataFrame
resp = client.get(
    "debt_to_penny",
    fields=["record_date", "debt_held_public_amt", "intragov_hold_amt", "tot_pub_debt_out_amt"],
    sort="-record_date",
    page_size=200,
)

df = resp.to_dataframe()

# Convert to proper numeric types
for col in ["debt_held_public_amt", "intragov_hold_amt", "tot_pub_debt_out_amt"]:
    df[col] = df[col].replace("null", None).astype(float)

df["record_date"] = df["record_date"].astype("datetime64[ns]")
df = df.set_index("record_date").sort_index()

print(df.head(10).to_string())
print(f"\nShape: {df.shape}")
print(f"\nTotal debt (latest): ${df['tot_pub_debt_out_amt'].iloc[-1]:,.0f}")
