from collections import defaultdict

from src.exceptions import WorkbookValidationError


def validate_batches(batches):
    if not batches:
        raise WorkbookValidationError("No batch records were found in the workbook.")
    seen = defaultdict(list)
    for batch in batches:
        seen[batch.batch_number].append(batch)
        if not batch.analysis_items:
            raise WorkbookValidationError(f"Batch {batch.batch_number} has no analysis rows.")
        if not batch.container_numbers:
            raise WorkbookValidationError(f"Container number is missing for batch {batch.batch_number}.")
        if batch.production_date and batch.expiry_date and batch.expiry_date < batch.production_date:
            raise WorkbookValidationError(f"Expiry date is earlier than production date for batch {batch.batch_number}.")
        if batch.quantity_kg <= 0:
            raise WorkbookValidationError(f"Quantity must be greater than zero for batch {batch.batch_number}.")
    for number, group in seen.items():
        if len(group) > 1:
            raise WorkbookValidationError(f"Batch {number} is declared more than once with conflicting or ambiguous data.")
    return batches
