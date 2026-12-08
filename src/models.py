from datetime import date
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field


class SourceReference(BaseModel):
    worksheet: str
    cell: str


class AnalysisItem(BaseModel):
    original_property_name: str
    display_property_name: str
    uom: str = ""
    original_specification: str = ""
    normalized_specification: str = ""
    measurement: str
    source: SourceReference


class ProductData(BaseModel):
    name: str
    subtitle: str


class ValidationIssue(BaseModel):
    field: str
    message: str
    worksheet: Optional[str] = None
    cell: Optional[str] = None
    severity: str = "error"


class BatchData(BaseModel):
    product: ProductData
    batch_number: str
    production_date: Optional[date] = None
    expiry_date: Optional[date] = None
    quantity_kg: Decimal
    container_numbers: list[str] = Field(default_factory=list)
    analysis_items: list[AnalysisItem] = Field(default_factory=list)
    source_worksheet: str


class CertificateResult(BaseModel):
    batch_number: str
    filename: str
    content: bytes
