from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Type, TypeVar

T = TypeVar("T")


@dataclass
class ResponseMeta:
    count: int
    total_count: int
    total_pages: int
    labels: Dict[str, str]
    data_types: Dict[str, str]
    data_formats: Dict[str, str]

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> ResponseMeta:
        return cls(
            count=d.get("count", 0),
            total_count=d.get("total-count", 0),
            total_pages=d.get("total-pages", 0),
            labels=d.get("labels", {}),
            data_types=d.get("dataTypes", {}),
            data_formats=d.get("dataFormats", {}),
        )


@dataclass
class ResponseLinks:
    self_: Optional[str]
    first: Optional[str]
    prev: Optional[str]
    next: Optional[str]
    last: Optional[str]

    @property
    def has_next(self) -> bool:
        return self.next is not None

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> ResponseLinks:
        return cls(
            self_=d.get("self"),
            first=d.get("first"),
            prev=d.get("prev"),
            next=d.get("next"),
            last=d.get("last"),
        )


@dataclass
class APIResponse:
    """Parsed response from the Treasury Fiscal Data API."""

    data: List[Dict[str, Any]]
    meta: ResponseMeta
    links: ResponseLinks

    def to_models(self, model_class: Type[T]) -> List[T]:
        """Deserialize each record into *model_class* instances."""
        return [model_class(**record) for record in self.data]

    def to_dataframe(self):
        """Convert data to a pandas DataFrame.

        Requires ``pandas`` to be installed::

            pip install pandas
        """
        try:
            import pandas as pd  # type: ignore
        except ImportError as exc:
            raise ImportError(
                "pandas is required for to_dataframe(). Install with: pip install pandas"
            ) from exc
        return pd.DataFrame(self.data)

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> APIResponse:
        return cls(
            data=d.get("data", []),
            meta=ResponseMeta.from_dict(d.get("meta", {})),
            links=ResponseLinks.from_dict(d.get("links", {})),
        )
