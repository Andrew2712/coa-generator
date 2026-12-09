import re

from src.utils.text_utils import clean_text


def extract_uom(property_name: str) -> tuple[str, str]:
    text = clean_text(property_name)
    patterns = [r"\s+(g\s*/\s*100\s*g)$", r"\s+(ppm)$", r"\s+(Ω\s*[·.]?\s*m)$", r"\s*(%)$"]
    for pattern in patterns:
        match = re.search(pattern, text, re.I)
        if match:
            return text[:match.start()].strip(), re.sub(r"\s+", "", match.group(1))
    if text.casefold() == "oil dispersion":
        return text, "%"
    return text, ""
