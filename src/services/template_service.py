from copy import deepcopy
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree

from src.exceptions import TemplateError
from src.models import BatchData
from src.utils.date_utils import display_date
from src.utils.quantity_utils import format_quantity
from src.utils.file_utils import safe_filename

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
}
W = "{%s}" % NS["w"]
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"
TITLE_FONT = "FracturaND"
TABLE_HEADER_SIZE = "18"  # Word stores font sizes in half-points.


def _text_nodes(element):
    return element.xpath(".//w:t", namespaces=NS)


def _paragraph_text(paragraph):
    return "".join(node.text or "" for node in _text_nodes(paragraph))


def _apply_title_font(paragraph):
    fonts = paragraph.xpath(
        "./w:pPr/w:rPr/w:rFonts | ./w:r[w:t]/w:rPr/w:rFonts", namespaces=NS
    )
    for font in fonts:
        font.set(W + "ascii", TITLE_FONT)
        font.set(W + "hAnsi", TITLE_FONT)
    for bold in paragraph.xpath(
        "./w:pPr/w:rPr/w:b | ./w:pPr/w:rPr/w:bCs | "
        "./w:r[w:t]/w:rPr/w:b | ./w:r[w:t]/w:rPr/w:bCs", namespaces=NS
    ):
        bold.set(W + "val", "0")


def _replace_phrase(paragraph, old, new):
    nodes = _text_nodes(paragraph)
    full = "".join(node.text or "" for node in nodes)
    start = full.find(old)
    if start < 0:
        return False
    end = start + len(old)
    offset = 0
    target = None
    for node in nodes:
        value = node.text or ""
        nstart, nend = offset, offset + len(value)
        if nstart < end and nend > start and target is None:
            target = node
        left = value[:max(0, start - nstart)] if nstart < start else ""
        right = value[max(0, end - nstart):] if nend > end else ""
        if nstart < start and nend <= start:
            pass
        elif nstart >= end:
            pass
        else:
            node.text = left + (new if node is target else "") + right
        offset = nend
    if target is not None:
        target.set(W + "space", "preserve")
    return True


def _replace_after_label(paragraph, label, replacement):
    nodes = _text_nodes(paragraph)
    full = "".join(node.text or "" for node in nodes)
    index = full.casefold().find(label.casefold())
    if index < 0:
        return False
    suffix = full[index + len(label):]
    leading = suffix[:len(suffix) - len(suffix.lstrip(" \t\u00a0"))]
    start = index + len(label) + len(leading)
    end = len(full.rstrip())
    offset = 0
    target = None
    for node in nodes:
        value = node.text or ""
        nstart, nend = offset, offset + len(value)
        if nstart < end and nend > start:
            target = node
        offset = nend
    if target is None:
        return False
    offset = 0
    for node in nodes:
        value = node.text or ""
        nstart, nend = offset, offset + len(value)
        if nend <= start or nstart >= start:
            if nstart >= start and nstart < end:
                node.text = replacement if node is target else ""
        else:
            keep = value[:start - nstart]
            # Preserve the original visual spacer following the field label.
            spacer = value[max(0, index + len(label) - nstart):start - nstart]
            node.text = keep if target is not node else keep + replacement
            if target is not node and spacer:
                node.text = keep
        offset = nend
    target.set(W + "space", "preserve")
    return True


def _set_cell(cell, value):
    paragraphs = cell.xpath("./w:p", namespaces=NS)
    if not paragraphs:
        return
    text = str(value) if value is not None and str(value).strip() else "-"
    if text.strip() == "-":
        # LibreOffice reads a lone equation hyphen as a minus with a missing operand.
        for equation in cell.xpath("./w:p//m:oMathPara | ./w:p//m:oMath[not(ancestor::m:oMathPara)]", namespaces=NS):
            equation.getparent().remove(equation)
        text = "-"
    # Specification placeholders use Word equation text. Reuse their runs and formatting.
    nodes = cell.xpath("./w:p//w:t | ./w:p//m:t", namespaces=NS)
    if not nodes:
        run = etree.SubElement(paragraphs[0], W + "r")
        node = etree.SubElement(run, W + "t")
        nodes = [node]
    nodes[0].text = text
    nodes[0].set(XML_SPACE, "preserve")
    for node in nodes[1:]:
        node.text = ""


def normalize_equation_dashes(docx_content: bytes) -> bytes:
    """Make dashes safe for PDF conversion, including in previously generated DOCX files."""
    with ZipFile(BytesIO(docx_content)) as source:
        root = etree.fromstring(source.read("word/document.xml"))
        changed = False
        for cell in root.xpath("./w:body/w:tbl[1]/w:tr/w:tc[.//m:t]", namespaces=NS):
            text = "".join(cell.xpath(".//w:t/text() | .//m:t/text()", namespaces=NS)).strip()
            if text == "-":
                _set_cell(cell, text)
                changed = True
        if not changed:
            return docx_content

        output = BytesIO()
        with ZipFile(output, "w", ZIP_DEFLATED) as target:
            for name in source.namelist():
                content = (etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
                           if name == "word/document.xml" else source.read(name))
                target.writestr(name, content)
    return output.getvalue()


def _fill_template_xml(document_root, batch: BatchData):
    body = document_root.find("w:body", NS)
    paragraphs = body.xpath("./w:p", namespaces=NS)
    for paragraph in paragraphs:
        text = _paragraph_text(paragraph)
        if text.strip() == "Certificate of Analysis":
            _apply_title_font(paragraph)
        elif "Batch Number:" in text:
            _replace_after_label(paragraph, "Batch Number:", batch.batch_number)
        elif "Production Date:" in text:
            if batch.production_date:
                _replace_after_label(paragraph, "Production Date:", display_date(batch.production_date))
            else:
                body.remove(paragraph)
        elif "Expiry Date:" in text:
            if batch.expiry_date:
                _replace_after_label(paragraph, "Expiry Date:", display_date(batch.expiry_date))
            else:
                body.remove(paragraph)
        elif "Quantity:" in text:
            _replace_after_label(paragraph, "Quantity:", format_quantity(batch.quantity_kg))
    tables = body.xpath("./w:tbl", namespaces=NS)
    if not tables:
        raise TemplateError("The Word template has no analysis table.")
    table = tables[0]
    rows = table.xpath("./w:tr", namespaces=NS)
    container_index = next((i for i, row in enumerate(rows) if "Container No" in "".join(row.xpath(".//w:t/text()", namespaces=NS))), None)
    if container_index is None or container_index < 2:
        raise TemplateError("Could not find the existing Container No. row in the Word template.")
    # The original 12-point headers wrap in LibreOffice. Keep the column widths
    # and use one size that fits both long labels with the observed PDF fonts.
    for size in rows[0].xpath("./w:tc/w:p//w:rPr/*[self::w:sz or self::w:szCs]", namespaces=NS):
        size.set(W + "val", TABLE_HEADER_SIZE)
    first_data_row = 1
    existing_property_rows = rows[first_data_row:container_index]
    prototype = existing_property_rows[-1]
    # Resize only the existing property rows; all new rows clone the template's own formatting.
    desired = len(batch.analysis_items)
    current = len(existing_property_rows)
    if desired < current:
        for row in existing_property_rows[desired:]:
            table.remove(row)
    elif desired > current:
        for offset in range(desired - current):
            table.insert(container_index + offset, deepcopy(prototype))
    rows = table.xpath("./w:tr", namespaces=NS)
    container_index = next(i for i, row in enumerate(rows) if "Container No" in "".join(row.xpath(".//w:t/text()", namespaces=NS)))
    property_rows = rows[1:container_index]
    for row, item in zip(property_rows, batch.analysis_items):
        cells = row.xpath("./w:tc", namespaces=NS)
        if len(cells) != 4:
            raise TemplateError("The template analysis rows no longer have four columns.")
        for cell, value in zip(cells, (item.display_property_name, item.uom, item.normalized_specification, item.measurement)):
            _set_cell(cell, value)
    container_row = rows[container_index]
    cells = container_row.xpath("./w:tc", namespaces=NS)
    if len(cells) < 2:
        raise TemplateError("The Container No. row is malformed.")
    _set_cell(cells[-1], ", ".join(batch.container_numbers))
    return document_root


def _update_header(header_xml: bytes, product_heading: str) -> bytes:
    root = etree.fromstring(header_xml)
    for paragraph in root.xpath(".//w:p", namespaces=NS):
        text = _paragraph_text(paragraph)
        if text.upper().startswith("TITANIUM DIOXIDE "):
            nodes = _text_nodes(paragraph)
            if nodes:
                nodes[0].text = product_heading
                for node in nodes[1:]:
                    node.text = ""
            break
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def _update_subtitle(document_xml: bytes, subtitle: str) -> bytes:
    root = etree.fromstring(document_xml)
    for paragraph in root.xpath(".//w:p", namespaces=NS):
        if _paragraph_text(paragraph).startswith("Rutile Titanium Dioxide"):
            nodes = _text_nodes(paragraph)
            if nodes:
                nodes[0].text = subtitle
                for node in nodes[1:]:
                    node.text = ""
                _apply_title_font(paragraph)
            return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def generate_certificate(batch: BatchData, template_path) -> tuple[str, bytes]:
    if not template_path.exists():
        raise TemplateError(f"Template not found: {template_path}")
    output = BytesIO()
    with ZipFile(template_path, "r") as source, ZipFile(output, "w", ZIP_DEFLATED) as target:
        names = source.namelist()
        header_part = None
        rels_name = "word/_rels/document.xml.rels"
        rels = etree.fromstring(source.read(rels_name))
        rel_ns = {"r": "http://schemas.openxmlformats.org/package/2006/relationships"}
        doc_root = etree.fromstring(source.read("word/document.xml"))
        for rel in rels.xpath("./r:Relationship", namespaces=rel_ns):
            if "header" in rel.get("Type", ""):
                candidate = "word/" + rel.get("Target", "").replace("../", "")
                if candidate in names:
                    raw = source.read(candidate)
                    if b"TITANIUM DIOXIDE" in raw:
                        header_part = candidate
                        break
        _fill_template_xml(doc_root, batch)
        for name in names:
            payload = source.read(name)
            if name == "word/document.xml":
                payload = _update_subtitle(etree.tostring(doc_root, xml_declaration=True, encoding="UTF-8", standalone=True), batch.product.subtitle)
            elif name == header_part:
                payload = _update_header(payload, batch.product.name)
            target.writestr(name, payload)
    filename = safe_filename(f"COA_{batch.batch_number}.docx")
    return filename, output.getvalue()
