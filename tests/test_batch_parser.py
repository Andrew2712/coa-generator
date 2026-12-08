from io import BytesIO
from openpyxl import Workbook
import pytest

from src.exceptions import WorkbookValidationError
from src.parsers.batch_parser import parse_batch_identifier
from src.services.extraction_service import extract_workbook


def _workbook(batch_a, batch_b, measurement_a=11, measurement_b=22):
    wb = Workbook()
    ws = wb.active
    ws.append(["PRODUCT NAME", "P"])
    ws.append(["PRODUCTION&EXPIRY DATE", "010126-311227"])
    ws.append(["ITEM", "SPECIFICATION", "BATCH NUMBER", "BATCH NUMBER"])
    ws.append([None, None, batch_a, batch_b])
    ws.append(["Property", "1Min", measurement_a, measurement_b])
    ws.append(["Container No", None, "C1", "C2"])
    out = BytesIO()
    wb.save(out)
    return out.getvalue()


def test_batch_quantity_and_full_width_parentheses():
    assert parse_batch_identifier("0000123456（8.5MT）") == ("0000123456", "8.5MT")
    assert parse_batch_identifier("77772300926(24MT)") == ("77772300926", "24MT")


def test_duplicate_compatible_batch_consolidates():
    data = _workbook("12345678 (10MT)", "12345678 (10MT)", 11, 11)
    batches = extract_workbook(data)
    assert len(batches) == 1
    assert [item.measurement for item in batches[0].analysis_items] == ["11"]


def test_duplicate_conflicting_batch_is_rejected():
    with pytest.raises(WorkbookValidationError, match="conflicting values"):
        extract_workbook(_workbook("12345678 (10MT)", "12345678 (10MT)", 11, 12))


def test_arbitrary_six_digit_measurement_is_not_a_batch():
    wb = Workbook()
    ws = wb.active
    ws.append(["PRODUCT NAME", "P"])
    ws.append(["PRODUCTION&EXPIRY DATE", "010126-311227"])
    ws.append(["ITEM", "SPECIFICATION", "BATCH NUMBER"])
    ws.append(["Property", "1Min", 123456])
    out = BytesIO()
    wb.save(out)
    with pytest.raises(WorkbookValidationError, match="identifier"):
        extract_workbook(out.getvalue())


def test_missing_batch_identifier_is_validated_even_if_measurement_is_numeric():
    wb = Workbook()
    ws = wb.active
    ws.append(["PRODUCT NAME", "P"])
    ws.append(["PRODUCTION&EXPIRY DATE", "010126-311227"])
    ws.append(["ITEM", "SPECIFICATION", "BATCH NUMBER"])
    ws.append([None, None, None])
    ws.append(["Property", "1Min", 123456])
    out = BytesIO()
    wb.save(out)
    with pytest.raises(WorkbookValidationError, match="identifier"):
        extract_workbook(out.getvalue())


def test_missing_measurement_remains_blank_for_its_own_batch():
    batches = extract_workbook(_workbook("12345678(10MT)", "12345679(8MT)", 11, None))
    assert [batch.analysis_items[0].measurement for batch in batches] == ["11", ""]
