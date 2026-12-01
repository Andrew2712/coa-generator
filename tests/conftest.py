from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def sample_bytes():
    return (ROOT / "input.xlsx").read_bytes()


@pytest.fixture
def template_path():
    return ROOT / "assets" / "templates" / "original_template.docx"
