from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from datetime import date
from decimal import Decimal


class LineItem(BaseModel):
    """Invoice line item"""
    description: str
    quantity: Optional[float] = None
    unit_price: Optional[Decimal] = None
    amount: Decimal
    confidence: float = Field(..., ge=0.0, le=1.0)


class VendorDetails(BaseModel):
    """Vendor information"""
    name: str
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    tax_id: Optional[str] = None
    confidence: float = Field(..., ge=0.0, le=1.0)


class InvoiceData(BaseModel):
    """Invoice extraction data"""
    invoice_number: str
    invoice_date: date
    due_date: Optional[date] = None

    vendor: VendorDetails

    line_items: List[LineItem]

    subtotal: Optional[Decimal] = None
    tax_amount: Optional[Decimal] = None
    total_amount: Decimal

    payment_terms: Optional[str] = None
    purchase_order: Optional[str] = None
    currency: str = "USD"

    # Field-level confidence scores
    field_confidences: dict = {}

    @field_validator('total_amount', 'subtotal', 'tax_amount')
    @classmethod
    def validate_amounts(cls, v):
        if v is not None and v < 0:
            raise ValueError('Amount cannot be negative')
        return v

    @field_validator('due_date')
    @classmethod
    def validate_due_date(cls, v, info):
        if v and 'invoice_date' in info.data:
            if v < info.data['invoice_date']:
                raise ValueError('Due date cannot be before invoice date')
        return v


class InvoiceExtractionResponse(BaseModel):
    """Response schema for invoice extraction"""
    document_id: int
    extraction_id: int
    data: InvoiceData
    overall_confidence: float
    processing_time: float
    is_validated: bool = False
    has_manual_edits: bool = False
