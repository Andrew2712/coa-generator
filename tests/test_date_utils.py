from datetime import date
from src.utils.date_utils import parse_date, parse_date_range


def test_compact_date_range():
    assert parse_date_range("300926-290928") == (date(2026, 9, 30), date(2028, 9, 29))


def test_supported_separators_and_native_dates():
    assert parse_date("2026-09-30") == date(2026, 9, 30)
    assert parse_date("30/09/2026") == date(2026, 9, 30)
