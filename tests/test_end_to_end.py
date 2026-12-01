from src.services.certificate_generator import generate_all
from src.services.extraction_service import extract_workbook
from src.services.export_service import zip_certificates
from zipfile import ZipFile
from io import BytesIO


def test_one_certificate_and_zip(sample_bytes, template_path):
    batches = extract_workbook(sample_bytes)
    results = generate_all(batches, template_path)
    assert len(results) == len(batches) == 1
    with ZipFile(BytesIO(zip_certificates(results))) as archive:
        assert archive.namelist() == [results[0].filename]


def test_multi_batch_zip_has_one_file_per_batch(template_path):
    from io import BytesIO
    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active
    ws.append(["PRODUCT NAME", "P"])
    ws.append(["PRODUCTION&EXPIRY DATE", "010126-311227"])
    ws.append(["ITEM", "SPECIFICATION", "BATCH NUMBER", "BATCH NUMBER"])
    ws.append([None, None, "000000123456(10MT)", "000000123457(8MT)"])
    ws.append(["Property", "1Min", 11, 22])
    ws.append(["Container No", None, "C1", "C2"])
    data = BytesIO()
    wb.save(data)
    batches = extract_workbook(data.getvalue())
    results = generate_all(batches, template_path)
    assert len(results) == 2
    with ZipFile(BytesIO(zip_certificates(results))) as archive:
        assert len(archive.namelist()) == 2
        for filename in archive.namelist():
            with ZipFile(BytesIO(archive.read(filename))) as document:
                from lxml import etree
                ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
                root = etree.fromstring(document.read("word/document.xml"))
                assert len(root.xpath(".//w:body/w:tbl/w:tr", namespaces=ns)) == 3
