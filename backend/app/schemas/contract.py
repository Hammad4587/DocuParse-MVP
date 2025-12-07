from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import date


class Party(BaseModel):
    """Contract party"""
    name: str
    role: str  # e.g., "buyer", "seller", "lessor", "lessee"
    address: Optional[str] = None
    confidence: float = Field(..., ge=0.0, le=1.0)


class ContractTerm(BaseModel):
    """Contract term or clause"""
    term_type: str  # e.g., "payment", "delivery", "warranty"
    description: str
    confidence: float = Field(..., ge=0.0, le=1.0)


class Signatory(BaseModel):
    """Contract signatory"""
    name: str
    title: Optional[str] = None
    date_signed: Optional[date] = None
    confidence: float = Field(..., ge=0.0, le=1.0)


class ContractData(BaseModel):
    """Contract extraction data"""
    contract_type: str  # e.g., "sales", "lease", "service", "employment"
    contract_title: Optional[str] = None

    parties: List[Party]

    effective_date: Optional[date] = None
    expiration_date: Optional[date] = None
    renewal_date: Optional[date] = None

    key_terms: List[ContractTerm]

    signatories: List[Signatory]

    contract_value: Optional[str] = None  # May be text like "$1M over 3 years"

    field_confidences: dict = {}


class ContractExtractionResponse(BaseModel):
    """Response schema for contract extraction"""
    document_id: int
    extraction_id: int
    data: ContractData
    overall_confidence: float
    processing_time: float
    is_validated: bool = False
    has_manual_edits: bool = False
