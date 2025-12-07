from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class ExtractionBase(BaseModel):
    """Base extraction schema"""
    extracted_data: Dict[str, Any]
    field_confidences: Dict[str, float]
    overall_confidence: float


class ExtractionCreate(ExtractionBase):
    """Schema for creating extractions"""
    document_id: int
    processing_time: float
    extraction_version: str = "1.0"


class ExtractionUpdate(BaseModel):
    """Schema for updating extractions (user edits)"""
    extracted_data: Dict[str, Any]
    edited_fields: list[str]


class ExtractionResponse(ExtractionBase):
    """Schema for extraction responses"""
    id: int
    document_id: int
    is_validated: bool
    validated_at: Optional[datetime] = None
    has_manual_edits: bool
    edited_fields: Optional[list] = None
    processing_time: float
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
