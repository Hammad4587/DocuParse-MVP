from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from enum import Enum


class BatchStatus(str, Enum):
    """Batch status enum"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    PARTIALLY_FAILED = "partially_failed"
    FAILED = "failed"


class BatchDocumentStatus(BaseModel):
    """Status of a document within a batch"""
    document_id: int
    filename: str
    status: str
    error_message: Optional[str] = None
    progress_percentage: float = 0.0


class BatchCreate(BaseModel):
    """Schema for creating batches"""
    name: Optional[str] = None


class BatchResponse(BaseModel):
    """Schema for batch responses"""
    id: int
    name: Optional[str]
    total_documents: int
    processed_documents: int
    successful_documents: int
    failed_documents: int
    status: BatchStatus
    progress_percentage: float
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    documents: List[BatchDocumentStatus] = []

    class Config:
        from_attributes = True


class BatchListResponse(BaseModel):
    """Schema for list of batches"""
    batches: List[BatchResponse]
    total: int
