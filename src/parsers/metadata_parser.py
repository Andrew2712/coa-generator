from datetime import date, datetime

from src.exceptions import WorkbookValidationError
from src.utils.text_utils import normalize_label


ALIASES = {
    "product": ("product name", "product", "material name", "product description"),
    "dates": ("production expiry date", "production and expiry date", "production date expiry date"),
    "production_date": ("production date", "manufacturing date"),
    "expiry_date": ("expiry date", "expiration date", "expiry"),
    "quantity": ("quantity", "batch quantity", "qty"),
    "container": ("container no", "container number", "container"),
}


def find_metadata(ws):
    result = {}
    for row in ws.iter_rows():
        for cell in row:
            label = normalize_label(cell.value)
            if not label:
                continue
            for field, aliases in ALIASES.items():
                normalized_aliases = [normalize_label(alias) for alias in aliases]
                if label in normalized_aliases or any(label.startswith(alias) for alias in normalized_aliases):
                    value = None
                    # Search to the right first, then below for label/value forms.
                    for col in range(cell.column + 1, ws.max_column + 1):
                        candidate = ws.cell(cell.row, col).value
                        if candidate is not None and str(candidate).strip():
                            value = candidate
                            break
                    if value is None:
                        for r in range(cell.row + 1, min(ws.max_row, cell.row + 2) + 1):
                            candidate = ws.cell(r, cell.column + 1).value
                            if candidate is not None and str(candidate).strip():
                                value = candidate
                                break
                    if value is not None:
                        result.setdefault(field, (value, cell.coordinate))
    return result


def require_metadata(metadata, key):
    if key not in metadata:
        raise WorkbookValidationError(f"Could not find {key} in the workbook. Check worksheet labels or use a supported label alias.")
    return metadata[key]
