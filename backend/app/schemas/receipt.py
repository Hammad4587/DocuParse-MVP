from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from decimal import Decimal


class ReceiptLineItem(BaseModel):
    """Receipt line item"""
    description: str
    quantity: Optional[int] = 1
    price: Decimal
    confidence: float = Field(..., ge=0.0, le=1.0)


class ReceiptData(BaseModel):
    """Receipt extraction data"""
    store_name: str
    store_location: Optional[str] = None
    store_address: Optional[str] = None

    transaction_date: datetime

    line_items: List[ReceiptLineItem]

    subtotal: Optional[Decimal] = None
    tax_amount: Optional[Decimal] = None
    total_amount: Decimal

    payment_method: Optional[str] = None  # cash, card, etc.
    card_last_four: Optional[str] = None

    receipt_number: Optional[str] = None
    currency: str = "USD"

    field_confidences: dict = {}


class ReceiptExtractionResponse(BaseModel):
    """Response schema for receipt extraction"""
    document_id: int
    extraction_id: int
    data: ReceiptData
    overall_confidence: float
    processing_time: float
    is_validated: bool = False
    has_manual_edits: bool = False
