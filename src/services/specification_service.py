import re

from src.utils.text_utils import clean_text


def normalize_specification(value) -> str:
    text = clean_text(value)
    # Preserve ranges and already explicit comparison symbols.
    match = re.fullmatch(r"(.+?)\s*(min|minimum)\s*", text, re.I)
    if match:
        return f"≥ {match.group(1).strip()}"
    match = re.fullmatch(r"(.+?)\s*(max|maximum)\s*", text, re.I)
    if match:
        return f"≤ {match.group(1).strip()}"
    text = re.sub(r"^\s*>=\s*", "≥ ", text)
    text = re.sub(r"^\s*<=\s*", "≤ ", text)
    text = re.sub(r"^\s*\+/-\s*", "± ", text)
    return text
