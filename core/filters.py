from __future__ import annotations

from typing import Any, List


class FilterBuilder:
    """Fluent builder for Treasury Fiscal Data API filter expressions.

    Conditions are joined with a comma (AND semantics).

    Example::

        f = (
            FilterBuilder()
            .eq("security_type", "Bill")
            .gte("auction_date", "2024-01-01")
            .lte("auction_date", "2024-12-31")
        )
        client.get("auctions", filters=f)
    """

    def __init__(self) -> None:
        self._conditions: List[str] = []

    def eq(self, field: str, value: Any) -> FilterBuilder:
        """Exact match: field == value."""
        self._conditions.append(f"{field}:eq:{value}")
        return self

    def neq(self, field: str, value: Any) -> FilterBuilder:
        """Not equal: field != value."""
        self._conditions.append(f"{field}:neq:{value}")
        return self

    def gt(self, field: str, value: Any) -> FilterBuilder:
        """Greater than: field > value."""
        self._conditions.append(f"{field}:gt:{value}")
        return self

    def gte(self, field: str, value: Any) -> FilterBuilder:
        """Greater than or equal: field >= value."""
        self._conditions.append(f"{field}:gte:{value}")
        return self

    def lt(self, field: str, value: Any) -> FilterBuilder:
        """Less than: field < value."""
        self._conditions.append(f"{field}:lt:{value}")
        return self

    def lte(self, field: str, value: Any) -> FilterBuilder:
        """Less than or equal: field <= value."""
        self._conditions.append(f"{field}:lte:{value}")
        return self

    def in_(self, field: str, values: List[Any]) -> FilterBuilder:
        """Membership: field in (v1, v2, ...)."""
        joined = ",".join(str(v) for v in values)
        self._conditions.append(f"{field}:in:({joined})")
        return self

    def build(self) -> str:
        if not self._conditions:
            raise ValueError("FilterBuilder has no conditions.")
        return ",".join(self._conditions)

    def __bool__(self) -> bool:
        return bool(self._conditions)

    def __str__(self) -> str:
        return self.build()

    def __repr__(self) -> str:
        return f"FilterBuilder(conditions={self._conditions!r})"
