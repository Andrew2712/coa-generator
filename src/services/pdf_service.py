import shutil
import subprocess
import tempfile
from pathlib import Path

import streamlit as st

from src.exceptions import CoAError


class PdfConversionError(CoAError):
    """DOCX-to-PDF conversion is unavailable or did not complete."""


def _find_libreoffice():
    for executable in ("soffice", "libreoffice"):
        found = shutil.which(executable)
        if found:
            return found
    windows_install = Path("C:/Program Files/LibreOffice/program/soffice.exe")
    if windows_install.is_file():
        return str(windows_install)
    return None


@st.cache_data(show_spinner=False, max_entries=32)
def convert_docx_to_pdf(docx_content: bytes, filename: str) -> bytes:
    """Convert the generated template-based DOCX without rebuilding its layout."""
    executable = _find_libreoffice()
    if not executable:
        raise PdfConversionError(
            "PDF export needs LibreOffice. Install it locally, or use the configured "
            "packages.txt on Streamlit Community Cloud, then restart the app."
        )

    with tempfile.TemporaryDirectory(prefix="coa-pdf-") as temp_dir:
        workdir = Path(temp_dir)
        input_path = workdir / Path(filename).name
        input_path.write_bytes(docx_content)
        try:
            completed = subprocess.run(
                [executable, "--headless", "--convert-to", "pdf", "--outdir", str(workdir), str(input_path)],
                capture_output=True,
                text=True,
                timeout=90,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise PdfConversionError(f"LibreOffice could not convert this certificate to PDF: {exc}") from exc

        output_path = input_path.with_suffix(".pdf")
        if completed.returncode != 0 or not output_path.is_file():
            detail = (completed.stderr or completed.stdout or "No conversion details were returned.").strip()
            raise PdfConversionError(f"LibreOffice could not convert this certificate to PDF: {detail}")
        return output_path.read_bytes()
