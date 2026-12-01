def merged_value_map(worksheet):
    """Map every coordinate in a merged range to its top-left anchor value."""
    result = {}
    for merged in worksheet.merged_cells.ranges:
        anchor = worksheet.cell(merged.min_row, merged.min_col).value
        for row in worksheet.iter_rows(min_row=merged.min_row, max_row=merged.max_row,
                                       min_col=merged.min_col, max_col=merged.max_col):
            for cell in row:
                result[cell.coordinate] = anchor
    return result
