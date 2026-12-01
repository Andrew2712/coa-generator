from datetime import date, datetime
import re

from src.exceptions import WorkbookValidationError
from src.utils.text_utils import clean_text


def parse_date(value) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = clean_text(value)
    compact_formats = ("%d%m%y",) if text.isdigit() and len(text) == 6 else ("%d%m%Y",) if text.isdigit() and len(text) == 8 else ()
    for fmt in (*compact_formats, "%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%d/%m/%y", "%d-%m-%y"):
        try:
            result = datetime.strptime(text, fmt).date()
            if fmt.endswith("%y") and result.year < 2000:
                result = result.replace(year=result.year + 2000)
            return result
        except ValueError:
            continue
    raise WorkbookValidationError(f"Could not interpret date {text!r}. Use DD/MM/YYYY or a supported Excel date.")


def parse_date_range(value) -> tuple[date, date]:
    if isinstance(value, (date, datetime)):
        raise WorkbookValidationError("A single date was found where production and expiry dates are required.")
    text = clean_text(value)
    match = re.fullmatch(r"\s*(\d{6}|\d{8})\s*[-–—/]\s*(\d{6}|\d{8})\s*", text)
    if not match:
        raise WorkbookValidationError(f"Could not interpret production/expiry date range {text!r}.")
    return parse_date(match.group(1)), parse_date(match.group(2))


def display_date(value: date) -> str:
    return value.strftime("%d/%m/%Y")
