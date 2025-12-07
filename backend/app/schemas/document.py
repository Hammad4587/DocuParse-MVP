from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class DocumentType(str, Enum):
    """Document type enum"""
    INVOICE = "invoice"
    RECEIPT = "receipt"
    CONTRACT = "contract"
    UNKNOWN = "unknown"


class ProcessingStatus(str, Enum):
    """Processing status enum"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class DocumentBase(BaseModel):
    """Base document schema"""
    filename: str
    document_type: Optional[DocumentType] = DocumentType.UNKNOWN
    type_confidence: Optional[float] = None


class DocumentCreate(DocumentBase):
    """Schema for creating documents"""
    file_path: str
    file_size: int
    mime_type: str = "application/pdf"


class DocumentResponse(DocumentBase):
    """Schema for document responses"""
    id: int
    file_path: str
    file_size: int
    mime_type: str
    status: ProcessingStatus
    error_message: Optional[str] = None
    uploaded_at: datetime
    processed_at: Optional[datetime] = None
    batch_id: Optional[int] = None

    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    """Schema for list of documents"""
    documents: list[DocumentResponse]
    total: int
