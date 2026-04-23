import pytest

from core.filters import FilterBuilder


def test_eq():
    assert FilterBuilder().eq("security_type", "Bill").build() == "security_type:eq:Bill"


def test_neq():
    assert FilterBuilder().neq("security_type", "CMB").build() == "security_type:neq:CMB"


def test_gt():
    assert FilterBuilder().gt("offering_amt", 0).build() == "offering_amt:gt:0"


def test_gte():
    assert FilterBuilder().gte("record_date", "2024-01-01").build() == "record_date:gte:2024-01-01"


def test_lt():
    assert FilterBuilder().lt("exchange_rate", 2).build() == "exchange_rate:lt:2"


def test_lte():
    assert FilterBuilder().lte("record_date", "2024-12-31").build() == "record_date:lte:2024-12-31"


def test_in():
    result = FilterBuilder().in_("security_type", ["Bill", "Note", "Bond"]).build()
    assert result == "security_type:in:(Bill,Note,Bond)"


def test_chaining_multiple_conditions():
    f = (
        FilterBuilder()
        .eq("security_type", "Bill")
        .gte("auction_date", "2024-01-01")
        .lte("auction_date", "2024-12-31")
    )
    result = f.build()
    assert result == "security_type:eq:Bill,auction_date:gte:2024-01-01,auction_date:lte:2024-12-31"


def test_str_conversion():
    f = FilterBuilder().eq("country", "Japan")
    assert str(f) == "country:eq:Japan"


def test_bool_true_when_conditions():
    f = FilterBuilder().eq("x", "y")
    assert bool(f) is True


def test_bool_false_when_empty():
    assert bool(FilterBuilder()) is False


def test_empty_raises_value_error():
    with pytest.raises(ValueError, match="no conditions"):
        FilterBuilder().build()


def test_repr():
    f = FilterBuilder().eq("a", "b")
    assert "FilterBuilder" in repr(f)
    assert "a:eq:b" in repr(f)
