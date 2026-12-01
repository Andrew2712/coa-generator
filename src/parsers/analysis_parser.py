from src.exceptions import WorkbookValidationError
from src.parsers.batch_parser import identify_batch_columns
from src.parsers.merged_cells import merged_value_map
from src.services.specification_service import normalize_specification
from src.utils.text_utils import cell_text, normalize_label
from src.utils.unit_utils import extract_uom


def locate_analysis_table(ws):
    for row in range(1, ws.max_row + 1):
        vals = {normalize_label(ws.cell(row, col).value): col for col in range(1, ws.max_column + 1)}
        prop = next((col for key, col in vals.items() if key in {"item", "property", "parameter", "test item"}), None)
        spec = next((col for key, col in vals.items() if "specification" in key or key == "spec"), None)
        batch = next((col for key, col in vals.items() if "batch" in key), None)
        if prop and spec and batch:
            return row, prop, spec, batch
    raise WorkbookValidationError("Could not find an analysis header row. Expected property/item, specification, and batch number headings.")


def extract_analysis(ws):
    header_row, property_col, spec_col, _ = locate_analysis_table(ws)
    merged_values = merged_value_map(ws)
    columns = identify_batch_columns(ws, header_row, property_col, merged_values)
    records = {parsed[0]: [] for _, _, parsed in columns}
    batch_columns = {col: parsed[0] for col, _, parsed in columns}
    container_row = None
    for row in range(header_row + 1, ws.max_row + 1):
        prop_raw = ws.cell(row, property_col).value
        prop_label = cell_text(prop_raw)
        if normalize_label(prop_label).startswith("container no") or normalize_label(prop_label) == "container number":
            container_row = row
            continue
        if not prop_label:
            continue
        spec_raw = ws.cell(row, spec_col).value
        for col, number in batch_columns.items():
            measurement = ws.cell(row, col).value
            if measurement is None:
                measurement = merged_values.get(ws.cell(row, col).coordinate)
            if measurement is None or str(measurement).strip() == "":
                raise WorkbookValidationError(f"Measurement is missing for {prop_label!r}, batch {number}, at {ws.cell(row, col).coordinate}.")
            display, uom = extract_uom(prop_label)
            record = {
                "original_property_name": prop_label,
                "display_property_name": display,
                "uom": uom,
                "original_specification": cell_text(spec_raw),
                "normalized_specification": normalize_specification(spec_raw),
                "measurement": cell_text(measurement),
                "source": {"worksheet": ws.title, "cell": ws.cell(row, col).coordinate},
            }
            prior = next((old for old in records[number] if old["original_property_name"].casefold() == prop_label.casefold()), None)
            if prior:
                if prior["measurement"] != record["measurement"] or prior["normalized_specification"] != record["normalized_specification"]:
                    raise WorkbookValidationError(f"Duplicate batch {number} has conflicting values for {prop_label!r} at {prior['source']['cell']} and {record['source']['cell']}.")
            else:
                records[number].append(record)
    containers = {}
    if container_row:
        for col, number in batch_columns.items():
            # Single merged container value applies to the sole identified batch.
            value = ws.cell(container_row, col).value
            if value is None:
                value = merged_values.get(ws.cell(container_row, col).coordinate)
            if value is not None and str(value).strip():
                containers.setdefault(number, [])
                cleaned = cell_text(value)
                if cleaned not in containers[number]:
                    containers[number].append(cleaned)
        if len(batch_columns) == 1:
            value = next((ws.cell(container_row, c).value for c in range(property_col + 1, ws.max_column + 1)
                          if ws.cell(container_row, c).value is not None), None)
            if value:
                number = next(iter(batch_columns.values()))
                containers.setdefault(number, [])
                cleaned = cell_text(value)
                if cleaned not in containers[number]:
                    containers[number].append(cleaned)
    return records, containers
