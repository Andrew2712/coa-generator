import base64
import os
import re
import shutil
import subprocess
import sys
import tempfile
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree

import streamlit as st
from pypdf import PdfReader
from pypdf.errors import PdfReadError
from streamlit.errors import StreamlitSecretNotFoundError

from src.exceptions import CoAError
from src.services.template_service import TITLE_FONT, normalize_equation_dashes

FRACTURA_FONT_SETTING = "COA_FRACTURA_FONT_BASE64"
TITLE_PATTERN = re.compile(r"\bCertificate\s+of\s+Analysis\b")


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


def convert_docx_to_pdf(docx_content: bytes, filename: str) -> bytes:
    """Convert the generated template-based DOCX without rebuilding its layout."""
    encoded_font = ""
    if sys.platform == "linux":
        encoded_font = os.getenv(FRACTURA_FONT_SETTING, "")
        if not encoded_font:
            try:
                encoded_font = st.secrets.get(FRACTURA_FONT_SETTING, "")
            except StreamlitSecretNotFoundError:
                pass
    return _convert_docx_to_pdf(docx_content, filename, encoded_font)


def pdf_title_fonts(pdf_content: bytes) -> set[str]:
    """Return the PDF font names used for the certificate title text."""
    fragments = []

    def collect(text, _cm, _tm, font, _size):
        name = str(font.get("/BaseFont", "")) if font else ""
        fragments.append((text, re.sub(r"^[A-Z]{6}\+", "", name.lstrip("/"))))

    try:
        page = PdfReader(BytesIO(pdf_content)).pages[0]
        page.extract_text(visitor_text=collect)
    except (PdfReadError, IndexError):
        return set()
    title = TITLE_PATTERN.search("".join(text for text, _ in fragments))
    if title is None:
        return set()
    fonts = set()
    start = 0
    for text, font in fragments:
        end = start + len(text)
        if text.strip() and font and start < title.end() and end > title.start():
            fonts.add(font)
        start = end
    return fonts


def _font_environment(workdir: Path, encoded_font: str):
    if not encoded_font:
        return None
    try:
        font = base64.b64decode(encoded_font.strip(), validate=True)
    except (TypeError, ValueError) as exc:
        raise PdfConversionError("The configured Fractura font is not valid Base64.") from exc
    if font.startswith(b"OTTO"):
        extension = ".otf"
    elif font.startswith(b"\x00\x01\x00\x00"):
        extension = ".ttf"
    else:
        raise PdfConversionError("The configured Fractura font must be an OpenType or TrueType font file.")

    font_dir = workdir / "fonts"
    font_dir.mkdir()
    (font_dir / f"{TITLE_FONT}{extension}").write_bytes(font)
    config = ElementTree.Element("fontconfig")
    ElementTree.SubElement(config, "include").text = "/etc/fonts/fonts.conf"
    ElementTree.SubElement(config, "dir").text = str(font_dir)
    ElementTree.SubElement(config, "cachedir").text = str(workdir / "font-cache")
    config_path = workdir / "fonts.conf"
    ElementTree.ElementTree(config).write(config_path, encoding="utf-8", xml_declaration=True)
    environment = os.environ.copy()
    environment.pop(FRACTURA_FONT_SETTING, None)
    environment["FONTCONFIG_FILE"] = str(config_path)
    return environment


@st.cache_data(show_spinner=False, max_entries=32)
def _convert_docx_to_pdf(docx_content: bytes, filename: str, encoded_font: str) -> bytes:
    executable = _find_libreoffice()
    if not executable:
        raise PdfConversionError(
            "PDF export needs LibreOffice. Install it locally, or use the configured "
            "packages.txt on Streamlit Community Cloud, then restart the app."
        )

    with tempfile.TemporaryDirectory(prefix="coa-pdf-") as temp_dir:
        workdir = Path(temp_dir)
        input_path = workdir / Path(filename).name
        input_path.write_bytes(normalize_equation_dashes(docx_content))
        try:
            completed = subprocess.run(
                [
                    executable,
                    f"-env:UserInstallation={(workdir / 'profile').as_uri()}",
                    "--headless", "--convert-to", "pdf", "--outdir", str(workdir), str(input_path),
                ],
                env=_font_environment(workdir, encoded_font),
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
