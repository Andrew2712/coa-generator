from decimal import Decimal, InvalidOperation
import re

from src.exceptions import WorkbookValidationError
from src.utils.text_utils import clean_text


def parse_quantity(value) -> Decimal:
    text = clean_text(value).replace(",", "")
    match = re.search(r"(?P<number>\d+(?:\.\d+)?)\s*(?P<unit>MT|MTS|KG|KGS|METRIC\s+TONS?)?\b", text, re.I)
    if not match:
        raise WorkbookValidationError(f"Could not interpret batch quantity {text!r}.")
    try:
        amount = Decimal(match.group("number"))
    except InvalidOperation as exc:
        raise WorkbookValidationError(f"Invalid quantity {text!r}.") from exc
    unit = (match.group("unit") or "kg").upper().replace(" ", "")
    return amount * 1000 if unit in {"MT", "MTS", "METRICTON", "METRICTONS"} else amount


def format_quantity(value: Decimal) -> str:
    return f"{format(value, 'f').rstrip('0').rstrip('.') if '.' in format(value, 'f') else format(value, 'f')} kg"
