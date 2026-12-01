from decimal import Decimal
import pytest
from src.utils.quantity_utils import format_quantity, parse_quantity


@pytest.mark.parametrize(("raw", "expected"), [("24MT", Decimal("24000")), ("8.5MTS", Decimal("8500.0")), ("8500 kg", Decimal("8500"))])
def test_quantity_conversion(raw, expected):
    assert parse_quantity(raw) == expected


def test_quantity_display():
    assert format_quantity(Decimal("24000")) == "24000 kg"
