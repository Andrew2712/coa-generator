from io import BytesIO

from openpyxl import load_workbook

from src.exceptions import WorkbookValidationError
from src.parsers.merged_cells import merged_value_map


def open_sheets(file_bytes: bytes):
    try:
        wb = load_workbook(BytesIO(file_bytes), data_only=True, read_only=False)
    except Exception as exc:
        raise WorkbookValidationError(f"Could not open this Excel workbook: {exc}") from exc
    sheets = []
    for ws in wb.worksheets:
        values = [cell.value for row in ws.iter_rows() for cell in row]
        if any(value is not None and str(value).strip() for value in values):
            sheets.append((ws, merged_value_map(ws)))
    if not sheets:
        raise WorkbookValidationError("The workbook has no non-empty worksheets.")
    return wb, sheets
