"""Generate a synthetic two-batch workbook for local acceptance testing."""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "testdata" / "synthetic_multi_batch.xlsx"
OUT.parent.mkdir(exist_ok=True)
wb = Workbook()
ws = wb.active
ws.title = "COA Data"
ws["A1"], ws["B1"] = "PRODUCT NAME", "Synthetic Product X"
ws["A2"], ws["B2"] = "PRODUCTION&EXPIRY DATE", "010126-311227"
ws["A3"], ws["B3"] = "QUANTITY", "must not be used for multiple batches"
ws.append([])
ws.append(["ITEM", "SPECIFICATION", "BATCH NUMBER", "BATCH NUMBER"])
ws.append([None, None, "000000123456（10MT）", "000000123457(8MT)"])
rows = [
    ("New property A", "93Min", 95.1, 96.2),
    ("New property B ±", "± 0.2", 0.1, -0.1),
]
for row in rows:
    ws.append(row)
ws.append(["Container No", None, "CONT_A", "CONT_B"])
for cell in ws[5]:
    cell.font = Font(bold=True)
    cell.alignment = Alignment(horizontal="center")
wb.save(OUT)
print(OUT)
