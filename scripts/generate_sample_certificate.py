"""Generate and verify a certificate from the supplied reference workbook."""
from pathlib import Path
import sys
from zipfile import ZipFile

from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config import TEMPLATE_PATH
from src.services.certificate_generator import generate_all
from src.services.extraction_service import extract_workbook

OUTPUT = ROOT / "outputs" / "sample_certificate.docx"
NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}

batches = extract_workbook((ROOT / "input.xlsx").read_bytes())
if len(batches) != 1:
    raise SystemExit(f"Expected one certificate for the supplied workbook; got {len(batches)}")
batch = batches[0]
certificates = generate_all(batches, TEMPLATE_PATH)
OUTPUT.parent.mkdir(exist_ok=True)
OUTPUT.write_bytes(certificates[0].content)

with ZipFile(OUTPUT) as package:
    document = etree.fromstring(package.read("word/document.xml"))
    text = "".join(document.xpath(".//w:t/text()", namespaces=NS))
    checks = {
        "batch": batch.batch_number in text,
        "production date": batch.production_date.strftime("%d/%m/%Y") in text,
        "expiry date": batch.expiry_date.strftime("%d/%m/%Y") in text,
        "quantity": f"{batch.quantity_kg} kg" in text,
        "container": batch.container_numbers[0] in text,
        "all measurements": all(item.measurement in text for item in batch.analysis_items),
        "all specifications": all(item.normalized_specification in text for item in batch.analysis_items),
        "correct analysis rows": len(document.xpath(".//w:body/w:tbl/w:tr", namespaces=NS)) == len(batch.analysis_items) + 2,
    }
    if not all(checks.values()):
        raise SystemExit(f"Certificate verification failed: {checks}")
    print("Verified:", checks)
    print("Output:", OUTPUT)
