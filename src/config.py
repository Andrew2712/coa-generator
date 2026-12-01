from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_PATH = ROOT / "assets" / "templates" / "original_template.docx"
MAX_UPLOAD_BYTES = 25 * 1024 * 1024
