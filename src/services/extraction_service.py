from src.exceptions import WorkbookValidationError
from src.models import AnalysisItem, BatchData, ProductData
from src.parsers.analysis_parser import extract_analysis, locate_analysis_table
from src.parsers.batch_parser import identify_batch_columns
from src.parsers.excel_parser import open_sheets
from src.parsers.merged_cells import merged_value_map
from src.parsers.metadata_parser import find_metadata, require_metadata
from src.services.validation_service import validate_batches
from src.utils.date_utils import parse_date, parse_date_range
from src.utils.quantity_utils import parse_quantity
from src.utils.text_utils import cell_text, normalize_label


def extract_workbook(file_bytes: bytes, subtitle_override: str | None = None):
    _, sheets = open_sheets(file_bytes)
    failures = []
    for ws, _ in sheets:
        try:
            analysis, containers = extract_analysis(ws)
            metadata = find_metadata(ws)
            product_raw, _ = require_metadata(metadata, "product")
            combined_dates = metadata.get("dates")
            separate_dates = "production_date" in metadata and "expiry_date" in metadata
            if not combined_dates and not separate_dates:
                raise WorkbookValidationError("Could not find a combined production/expiry date or separate production and expiry date labels.")
            qty_raw = metadata.get("quantity", (None, None))[0]
            batch_ids = list(analysis)
            if not batch_ids:
                raise WorkbookValidationError("No analysis measurements found.")
            batch_cells = {}
            header_row, prop_col, _, _ = locate_analysis_table(ws)
            for col, row, parsed in identify_batch_columns(ws, header_row, prop_col, merged_value_map(ws)):
                batch_cells[parsed[0]] = (parsed[1], ws.cell(row, col).coordinate)
            product = ProductData(name=cell_text(product_raw), subtitle=cell_text(subtitle_override or product_raw))
            batches = []
            for number in batch_ids:
                quantity_text, _cell = batch_cells[number]
                if not quantity_text:
                    if len(batch_ids) > 1:
                        raise WorkbookValidationError(f"Quantity is missing for batch {number}; a shared total quantity cannot be assigned to multiple batches.")
                    quantity_text = qty_raw
                if quantity_text is None:
                    raise WorkbookValidationError(f"Quantity is missing for batch {number}; add a quantity to its batch header or a shared quantity field.")
                # A value in the batch column is batch-specific; otherwise the labeled metadata value is shared.
                batch_col = ws[batch_cells[number][1]].column
                if combined_dates:
                    date_value = _metadata_for_batch(ws, combined_dates, batch_col)
                    production, expiry = parse_date_range(date_value)
                else:
                    production_value = _metadata_for_batch(ws, metadata["production_date"], batch_col)
                    expiry_value = _metadata_for_batch(ws, metadata["expiry_date"], batch_col)
                    production, expiry = parse_date(production_value), parse_date(expiry_value)
                items = [AnalysisItem(**item) for item in analysis[number]]
                batches.append(BatchData(product=product, batch_number=number,
                    production_date=production, expiry_date=expiry,
                    quantity_kg=parse_quantity(quantity_text),
                    container_numbers=containers.get(number, []),
                    analysis_items=items, source_worksheet=ws.title))
            return validate_batches(batches)
        except (WorkbookValidationError, ValueError) as exc:
            failures.append(f"{ws.title}: {exc}")
    raise WorkbookValidationError("No worksheet could be interpreted safely. " + " | ".join(failures))


def _metadata_for_batch(ws, entry, batch_col):
    value, coordinate = entry
    candidate = ws.cell(ws[coordinate].row, batch_col).value
    if candidate is not None and str(candidate).strip():
        return candidate
    return value
