import re

from src.exceptions import WorkbookValidationError
from src.utils.text_utils import clean_text


def parse_batch_identifier(value):
    text = clean_text(value)
    # A plausible batch identifier must begin with a digit and contain at least six digits.
    match = re.fullmatch(r"(?P<number>\d{6,})(?:\s*[（(]\s*(?P<qty>\d+(?:\.\d+)?\s*(?:MT|MTS|KG|KGS|METRIC\s+TONS?))\s*[）)])?", text, re.I)
    if not match:
        return None
    return match.group("number"), match.group("qty")


def identify_batch_columns(ws, header_row, property_col, merged_values=None):
    candidates = []
    declared_columns = []
    for col in range(property_col + 1, ws.max_column + 1):
        header = ws.cell(header_row, col).value
        if header is None and merged_values:
            header = merged_values.get(ws.cell(header_row, col).coordinate)
        if "batch" in clean_text(header).casefold():
            declared_columns.append(col)
        found = None
        # The identifier sits directly under its batch heading; don't scan measurement cells.
        for row in range(header_row, min(ws.max_row, header_row + 1) + 1):
            if row > header_row and ws.cell(row, property_col).value not in (None, ""):
                continue
            value = ws.cell(row, col).value
            if value is None and merged_values:
                value = merged_values.get(ws.cell(row, col).coordinate)
            parsed = parse_batch_identifier(value)
            if parsed:
                found = (row, parsed)
                break
        if found:
            candidates.append((col, *found))
    missing_ids = [col for col in declared_columns if col not in {item[0] for item in candidates}]
    if missing_ids:
        raise WorkbookValidationError(f"A batch-number header has no valid identifier directly below it (column {missing_ids[0]}).")
    if not candidates:
        raise WorkbookValidationError("No batch identifier was found below a batch header. Batch numbers must be text or numeric strings with at least six digits.")
    return candidates
