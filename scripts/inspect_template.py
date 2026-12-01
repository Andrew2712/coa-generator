"""Print structural details for the configured reference workbook and DOCX."""
from pathlib import Path
from zipfile import ZipFile

from lxml import etree
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}

workbook = load_workbook(ROOT / "input.xlsx", data_only=True)
print("Worksheets:", workbook.sheetnames)
for sheet in workbook:
    print(f"\n{sheet.title}: {sheet.calculate_dimension()}, merged={list(map(str, sheet.merged_cells.ranges))}")
    for row in sheet.iter_rows():
        populated = [f"{cell.coordinate}={cell.value!r}" for cell in row if cell.value is not None]
        if populated:
            print(" | ".join(populated))

with ZipFile(ROOT / "output (1).docx") as package:
    print("\nDOCX media:", [(n, len(package.read(n))) for n in package.namelist() if n.startswith("word/media/")])
    root = etree.fromstring(package.read("word/document.xml"))
    print("Body paragraphs:")
    for paragraph in root.xpath(".//w:body/w:p", namespaces=NS):
        print(" ", "".join(paragraph.xpath(".//w:t/text()", namespaces=NS)))
    for table in root.xpath(".//w:body/w:tbl", namespaces=NS):
        for row in table.xpath("./w:tr", namespaces=NS):
            print(" TABLE", ["".join(cell.xpath(".//w:t/text()", namespaces=NS)) for cell in row.xpath("./w:tc", namespaces=NS)])
    for part in package.namelist():
        if part.startswith("word/header") or part.startswith("word/footer"):
            xml = etree.fromstring(package.read(part))
            text = "".join(xml.xpath(".//w:t/text()", namespaces=NS))
            print(part, repr(text))
