from io import BytesIO
from openpyxl import Workbook

from src.services.extraction_service import extract_workbook


def test_reference_workbook_extracts_expected_data(sample_bytes):
    batches = extract_workbook(sample_bytes)
    assert len(batches) == 1
    batch = batches[0]
    assert batch.product.name == "TITANIUM DIOXIDE R 2617"
    assert batch.batch_number == "77772300926"
    assert str(batch.quantity_kg) == "24000"
    assert batch.production_date.strftime("%d/%m/%Y") == "30/09/2026"
    assert batch.expiry_date.strftime("%d/%m/%Y") == "29/09/2028"
    assert batch.container_numbers == ["SEKU1528845"]
    assert len(batch.analysis_items) == 11
    assert [(x.normalized_specification, x.measurement) for x in batch.analysis_items] == [
        ("≥ 93", "94.6"), ("≥ 97", "98.85"), ("≥ 110", "117"),
        ("≤ 20", "17.96"), ("≤ 30", "10"), ("≥ 60", "80"),
        ("≤ 0.5", "0.2"), ("≤ 0.10", "0.009"), ("6.0-9.0", "8.04"),
        ("≤ 0.5", "0.35"), ("≤ 100", "30"),
    ]


def test_synthetic_batches_do_not_mix_measurements():
    wb = Workbook()
    ws = wb.active
    ws.title = "COA"
    ws.append(["PRODUCT NAME", "Synthetic Product X"])
    ws.append(["PRODUCTION&EXPIRY DATE", "010126-311227"])
    ws.append(["QUANTITY", "40MT"])
    ws.append(["ITEM", "SPECIFICATION", "BATCH NUMBER", "BATCH NUMBER"])
    ws.append([None, None, "000000123456（10MT）", "000000123457(8MT)"])
    ws.append(["Property A", "93Min", 11, 22])
    ws.append(["Property B", "5Max", 33, 44])
    ws.append(["Container No", None, "CONT_A", "CONT_B"])
    stream = BytesIO()
    wb.save(stream)
    batches = extract_workbook(stream.getvalue())
    assert [b.batch_number for b in batches] == ["000000123456", "000000123457"]
    assert [str(b.quantity_kg) for b in batches] == ["10000", "8000"]
    assert [[i.measurement for i in b.analysis_items] for b in batches] == [["11", "33"], ["22", "44"]]
    assert [b.container_numbers for b in batches] == [["CONT_A"], ["CONT_B"]]


def test_shared_total_is_not_assigned_to_each_batch():
    wb = Workbook()
    ws = wb.active
    ws.append(["PRODUCT NAME", "P"])
    ws.append(["PRODUCTION&EXPIRY DATE", "010126-311227"])
    ws.append(["QUANTITY", "18MT"])
    ws.append(["ITEM", "SPECIFICATION", "BATCH NUMBER", "BATCH NUMBER"])
    ws.append([None, None, "12345601", "12345602"])
    ws.append(["Property", "1Min", 1, 2])
    ws.append(["Container No", None, "A", "B"])
    stream = BytesIO()
    wb.save(stream)
    try:
        extract_workbook(stream.getvalue())
        assert False, "A total quantity must not be duplicated across batches"
    except Exception as error:
        assert "cannot be assigned to multiple batches" in str(error)
