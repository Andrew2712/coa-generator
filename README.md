# Dynamic Certificate of Analysis Generator

A local Streamlit application that reads `.xlsx` workbooks and generates one Word Certificate of Analysis per validated batch. It uses the supplied DOCX as its template and makes no external API calls. Uploaded workbook content is processed in memory.

## Reference workbook mapping

The supplied `input.xlsx` has three worksheets. `Sheet1` contains the data in `A2:D24`; `Sheet2` and `Sheet3` are empty. The populated sheet has 32 merged ranges, including merged labels and batch/specification cells. Product, date, and shipment quantity metadata are label/value pairs in rows 4–9. The analysis header is on row 11, the batch identifier is in `C12`, the 11 property/specification/measurement records occupy rows 13–23, and the container is on row 24. The batch cell contains `77772300926（24MT）`.

The reference DOCX is copied unchanged to `assets/templates/original_template.docx`. It contains a four-column analysis table with a header, property rows, and a container row; an embedded PNG company logo in the header; a product heading in the header; subtitle and batch/date/quantity fields in the body; and fixed company and address text in the footer. Generation edits only those existing values and analysis rows. It retains the original DOCX package parts and copies untouched XML and media parts as-is.

## Features

- Ignores empty worksheets and resolves merged-cell values.
- Finds table headings from labels, detects batch identifiers, and preserves leading zeros.
- Extracts batch-specific measurements, quantities, dates when listed in the batch columns, and container numbers.
- Supports shared workbook metadata with multiple batch columns; a quantity suffix on each batch header (for example `7778031126 (24MT)`) sets that certificate's quantity even when the sheet also shows a shared shipment total.
- If production or expiry dates are absent, the review form warns the user but still allows generation. Any date the user does not provide is omitted from the certificate. Dates are never guessed.
- Rejects missing per-batch quantities when a multi-batch workbook only provides one shared total.
- Extracts property names and UOMs dynamically; converts `Min`/`Max` to `≥`/`≤` and preserves ranges and explicit symbols.
- Offers a review screen before generation, including editable product, subtitle, dates, quantity, container number, and measurements.
- Displays a dash in the certificate for missing UOM, specification, or measurement values. The analysis table retains all four columns.
- Produces individual DOCX and PDF download options, plus a ZIP of DOCX files for multiple certificates.
- Converts the generated DOCX to PDF with LibreOffice so the approved Word template remains the source layout.
- Keeps source references internally for each extracted measurement; those references are not added to certificates.

## Requirements

- Windows 10/11 (or another Python-capable platform)
- Python 3.11 or newer
- Microsoft Word or another DOCX reader for opening output
- LibreOffice for PDF downloads (Streamlit Community Cloud installs it from `packages.txt`)
- The `FracturaND-Bold` font on the computer opening the DOCX or running LibreOffice for PDF export. The template references this font without embedding it, so the renderer may substitute another font if it is unavailable.

## Install and run on Windows

If starting from a parent folder, create the project directory and move into it first:

```powershell
New-Item -ItemType Directory -Force coa-generator | Out-Null
Set-Location coa-generator
```

Open PowerShell in the project directory. The original template is already copied there. To restore it from the root reference file, run:

```powershell
New-Item -ItemType Directory -Force .\assets\templates | Out-Null
Copy-Item -LiteralPath '.\output (1).docx' -Destination '.\assets\templates\original_template.docx' -Force
```

Then install and start the app:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

If PowerShell blocks activation, use the venv executable directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

The template is already installed at `assets/templates/original_template.docx`. Keep that file in place. Upload an `.xlsx`, review each extracted batch, then select **Generate certificates** and use the DOCX or PDF download buttons. The app keeps the workflow inside one main container; the download buttons are green.

For PDF downloads on Windows, install LibreOffice and ensure `soffice.exe` is available on `PATH` (the app also checks the default `C:\Program Files\LibreOffice\program` location), then restart Streamlit. Streamlit Community Cloud installs LibreOffice from the root-level `packages.txt`; redeploy after adding or changing that file. DOCX downloads continue to work if LibreOffice is unavailable, and the PDF option reports the setup needed.

For the Fractura title in a hosted Linux PDF, either install the font on the host or provide a licensed `FracturaND-Bold` `.ttf` or `.otf` through the app's private settings if its license allows server use. On Windows, copy the font bytes as Base64 to your clipboard with PowerShell:

```powershell
[Convert]::ToBase64String([IO.File]::ReadAllBytes('C:\path\to\FracturaND-Bold.otf')) | Set-Clipboard
```

Add `COA_FRACTURA_FONT_BASE64 = "paste-the-base64-here"` as a top-level entry in **App settings → Secrets** on Streamlit Community Cloud, restart the app, and regenerate a PDF. The font is loaded into LibreOffice for the conversion. Check **Document Properties → Fonts** in the new PDF for Fractura. Keep the font file and Base64 value outside Git. For local Windows PDFs, install the font in Windows instead.

The download section warns if the PDF title uses a substitute font. It also converts standalone equation dashes in older certificates to plain text before PDF export.

## Tests and sample output

```powershell
python -m pytest
python scripts\generate_test_workbooks.py
```

The test suite checks the reference data values, date and quantity conversion, dynamic batch isolation, symbols, template media and fixed content, table structure, generated certificate count, and ZIP contents. The synthetic workbook script creates `testdata\synthetic_multi_batch.xlsx`.

To inspect the source file structures again:

```powershell
python scripts\inspect_template.py
```

## Troubleshooting

- **No batch identifier found:** Put a batch number in the batch column below a `BATCH NUMBER` heading. Identifiers must contain at least six digits. A quantity can be attached as `BatchID (10MT)` or `BatchID（10MT）`.
- **Missing product, quantity, or container:** Use a recognizable label such as `PRODUCT NAME`, `QUANTITY`, or `CONTAINER NO`. The application stops when a required value is unavailable rather than inventing it.
- **Missing production/expiry dates:** Enter an available date in the review form as DD/MM/YYYY. Dates are optional; an omitted date line will not appear in the generated certificate.
- **Multi-batch quantity:** Put each batch's own amount in its batch header (for example `BatchID (24MT)`). Shared totals are not divided across batches.
- **Unexpected measurements:** Check that the analysis header row contains `ITEM` or `PROPERTY` and `BATCH NUMBER`. Label the specification column `SPECIFICATION` when present. Each batch column should contain its own measurement values.
- **Template error:** Restore `assets/templates/original_template.docx` from the project copy. The application expects the existing four-column analysis table and its `Container No.` row.
- **Import error:** Activate `.venv` and run `pip install -r requirements.txt` again.
- **Port in use:** Start with `streamlit run app.py --server.port 8502`.
- **PDF option is unavailable:** Install LibreOffice locally and restart Streamlit. For Streamlit Community Cloud, confirm `packages.txt` is present at the repository root and redeploy.

## Privacy and limitations

Files are processed locally in application memory; the app does not upload laboratory data. No database, macro execution, or external AI service is used. Parsing is deliberately conservative: unfamiliar or conflicting layouts produce validation errors for correction. The output is not considered visually verified until it has been rendered and compared in the local environment.
