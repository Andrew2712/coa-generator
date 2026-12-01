from io import BytesIO
from copy import deepcopy
from hashlib import sha256
from zipfile import ZipFile
from lxml import etree

from src.services.extraction_service import extract_workbook
from src.services.template_service import generate_certificate

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}


def test_template_copy_is_an_unchanged_reference(template_path):
    reference = template_path.parents[2] / "output (1).docx"
    assert sha256(reference.read_bytes()).digest() == sha256(template_path.read_bytes()).digest()


def test_template_package_branding_and_fields_are_preserved(sample_bytes, template_path):
    batch = extract_workbook(sample_bytes)[0]
    name, content = generate_certificate(batch, template_path)
    assert name.endswith(".docx")
    with ZipFile(template_path) as original, ZipFile(BytesIO(content)) as generated:
        assert set(original.namelist()) == set(generated.namelist())
        assert original.read("word/media/image1.png") == generated.read("word/media/image1.png")
        for part in original.namelist():
            if part not in {"word/document.xml", "word/header2.xml"}:
                assert original.read(part) == generated.read(part), f"unexpected package change: {part}"
        for fixed in ["word/footer1.xml", "word/footer2.xml", "word/footer3.xml", "word/header1.xml", "word/header3.xml"]:
            assert original.read(fixed) == generated.read(fixed)
        root = etree.fromstring(generated.read("word/document.xml"))
        alltext = "".join(root.xpath(".//w:t/text()", namespaces=NS))
        assert "77772300926" in alltext and "30/09/2026" in alltext and "29/09/2028" in alltext
        assert "24000 kg" in alltext and "SEKU1528845" in alltext
        assert "77705010926" not in alltext and "DRYU2149589" not in alltext
        assert "Invoice" not in alltext and "Certificate Number" not in alltext
        assert "R-2629" not in alltext
        table = root.xpath(".//w:body/w:tbl", namespaces=NS)[0]
        assert len(table.xpath("./w:tr", namespaces=NS)) == 13
        assert len(table.xpath("./w:tblGrid/w:gridCol", namespaces=NS)) == 4
        rels = etree.fromstring(generated.read("word/_rels/document.xml.rels"))
        headers = ["word/" + rel.get("Target", "").replace("../", "") for rel in rels if "header" in rel.get("Type", "")]
        assert any("TITANIUM DIOXIDE R 2617" in "".join(etree.fromstring(generated.read(h)).xpath(".//w:t/text()", namespaces=NS)) for h in headers)


def test_analysis_table_expands_without_adding_columns(sample_bytes, template_path):
    batch = extract_workbook(sample_bytes)[0]
    batch.analysis_items.append(deepcopy(batch.analysis_items[-1]))
    batch.analysis_items[-1].display_property_name = "Additional source property"
    _, content = generate_certificate(batch, template_path)
    with ZipFile(BytesIO(content)) as package:
        root = etree.fromstring(package.read("word/document.xml"))
    table = root.xpath(".//w:body/w:tbl", namespaces=NS)[0]
    assert len(table.xpath("./w:tr", namespaces=NS)) == 14
    assert len(table.xpath("./w:tblGrid/w:gridCol", namespaces=NS)) == 4
