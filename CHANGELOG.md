# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-04-23

### Added

- `TreasuryClient` with generic `get()`, `iter_pages()`, and `get_all()` methods
- Typed convenience methods for 8 major datasets:
  - `get_public_debt()` → `DebtRecord`
  - `get_avg_interest_rates()` → `InterestRateRecord`
  - `get_auctions()` → `AuctionRecord`
  - `get_exchange_rates()` → `ExchangeRateRecord`
  - `get_interest_expense()` → `InterestExpenseRecord`
  - `get_savings_bonds()` → `SavingsBondsRecord`
  - `get_dts_operating_cash()` → `DtsOperatingCashRecord`
  - `get_top_collections_by_state()` → `TopByStateRecord`
- `FilterBuilder` fluent filter construction (`eq`, `neq`, `gt`, `gte`, `lt`, `lte`, `in_`)
- `APIResponse` dataclass with `.meta`, `.links`, `.to_dataframe()`, `.to_models()`
- Pydantic v2 models with automatic `"null"` string → `None` coercion
- Retry logic with configurable exponential backoff (via `urllib3`)
- Context manager support (`with TreasuryClient() as client`)
- Raw path access (`client.get("/v2/accounting/od/debt_to_penny")`)
- `TreasuryClient.list_endpoints()` static method
- 12 registered API endpoints (v1 and v2)
- Examples: `basic_usage`, `debt_analysis`, `auction_analysis`, `exchange_rates`, `pandas_export`
- Full test suite with mocked HTTP responses

[Unreleased]: https://github.com/user/fiscaldata-treasury-api/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/user/fiscaldata-treasury-api/releases/tag/v0.1.0
