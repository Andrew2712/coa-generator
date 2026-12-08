from datetime import date
from io import BytesIO
from openpyxl import Workbook
from docx import Document

from src.parsers.merged_cells import merged_value_map
from src.services.certificate_generator import generate_all
from src.services.extraction_service import extract_workbook
from src.services.validation_service import validate_batches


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


def test_shared_form_extracts_three_batches_and_omits_optional_dates(template_path):
    wb = Workbook()
    ws = wb.active
    ws.append(["PRODUCT NAME", "Shared Product"])
    ws.append(["QUANTITY", "72MTS"])
    ws.append(["ITEM", "SPECIFICATION", "BATCH NUMBER", "BATCH NUMBER", "BATCH NUMBER"])
    ws.append([None, None, "7778031126 (24MT)", "77778031126（24MT）", "77774300926 (24MT)"])
    ws.append(["Property A", "1Min", 11, 12, 13])
    ws.append(["Container No", None, "CONT-A", "CONT-B", "CONT-C"])
    out = BytesIO()
    wb.save(out)

    batches = extract_workbook(out.getvalue())

    assert len(batches) == 3
    assert [batch.batch_number for batch in batches] == ["7778031126", "77778031126", "77774300926"]
    assert [str(batch.quantity_kg) for batch in batches] == ["24000", "24000", "24000"]
    assert [batch.production_date for batch in batches] == [None, None, None]
    assert [batch.analysis_items[0].measurement for batch in batches] == ["11", "12", "13"]
    validate_batches(batches)
    certificates = generate_all(batches, template_path)
    assert len(certificates) == 3
    assert [certificate.batch_number for certificate in certificates] == [batch.batch_number for batch in batches]
    for certificate in certificates:
        document = Document(BytesIO(certificate.content))
        paragraph_text = " ".join(paragraph.text for paragraph in document.paragraphs)
        assert "Production Date:" not in paragraph_text
        assert "Expiry Date:" not in paragraph_text

    # A present production date remains, while a missing expiry date is omitted.
    batches[0].production_date = date(2026, 11, 10)
    single = generate_all([batches[0]], template_path)[0]
    paragraph_text = " ".join(paragraph.text for paragraph in Document(BytesIO(single.content)).paragraphs)
    assert "Production Date:" in paragraph_text
    assert "10/11/2026" in paragraph_text
    assert "Expiry Date:" not in paragraph_text
