import pytest
from src.utils.unit_utils import extract_uom


@pytest.mark.parametrize(("source", "name", "unit"), [
    ("TiO2 Content %", "TiO2 Content", "%"),
    ("Oil Absorption g/100g", "Oil Absorption", "g/100g"),
    ("The content of Fe ppm", "The content of Fe", "ppm"),
    ("Resistivity Ω·m", "Resistivity", "Ω·m"),
    ("Other property", "Other property", ""),
])
def test_property_uom_extraction(source, name, unit):
    assert extract_uom(source) == (name, unit)
