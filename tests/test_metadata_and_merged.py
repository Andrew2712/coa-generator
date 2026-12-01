from datetime import date
from io import BytesIO
from openpyxl import Workbook

from src.parsers.merged_cells import merged_value_map
from src.services.extraction_service import extract_workbook


def test_merged_cell_values_resolve_to_anchor():
    wb = Workbook()
    ws = wb.active
    ws["C1"] = "0000123456"
    ws.merge_cells("C1:D1")
    values = merged_value_map(ws)
    assert values["D1"] == "0000123456"


def test_separate_batch_specific_native_dates():
    wb = Workbook()
    ws = wb.active
    ws.append(["PRODUCT NAME", "P"])
    ws.append(["PRODUCTION DATE", None, date(2026, 1, 1), date(2026, 1, 2)])
    ws.append(["EXPIRY DATE", None, date(2027, 12, 31), date(2027, 12, 30)])
    ws.append(["ITEM", "SPECIFICATION", "BATCH NUMBER", "BATCH NUMBER"])
    ws.append([None, None, "000000123456(10MT)", "000000123457(8MT)"])
    ws.append(["Property", "1Min", 0, 2])
    ws.append(["Container No", None, "C1", "C2"])
    out = BytesIO()
    wb.save(out)
    batches = extract_workbook(out.getvalue())
    assert [(b.production_date, b.expiry_date) for b in batches] == [
        (date(2026, 1, 1), date(2027, 12, 31)),
        (date(2026, 1, 2), date(2027, 12, 30)),
    ]
    assert batches[0].analysis_items[0].measurement == "0"
