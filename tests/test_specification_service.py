import pytest
from src.services.specification_service import normalize_specification


@pytest.mark.parametrize(("source", "expected"), [
    ("93Min", "≥ 93"), ("110 Min", "≥ 110"), ("20Max", "≤ 20"),
    ("0.5 Max", "≤ 0.5"), ("> 2", "> 2"), ("< 3", "< 3"),
    ("± 0.2", "± 0.2"), ("+/- 0.2", "± 0.2"), ("6.0-9.0", "6.0-9.0"),
    ("≥ 4", "≥ 4"), ("<= 5", "≤ 5"),
])
def test_specification_symbols(source, expected):
    assert normalize_specification(source) == expected
