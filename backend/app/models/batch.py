from sqlalchemy import Column, Integer, String, DateTime, Enum, JSON, Float
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base


class BatchStatus(str, enum.Enum):
    """Enum for batch processing status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    PARTIALLY_FAILED = "partially_failed"
    FAILED = "failed"


class Batch(Base):
    """Batch model for processing multiple documents"""

    __tablename__ = "batches"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=True)  # User-defined batch name

    # Statistics
    total_documents = Column(Integer, default=0)
    processed_documents = Column(Integer, default=0)
    successful_documents = Column(Integer, default=0)
    failed_documents = Column(Integer, default=0)

    # Status
    status = Column(Enum(BatchStatus), default=BatchStatus.PENDING)

    # Progress tracking
    current_document_index = Column(Integer, default=0)
    progress_percentage = Column(Float, default=0.0)

    # Error tracking
    errors = Column(JSON)  # List of error messages

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    # Relationships
    documents = relationship("Document", back_populates="batch")

    def __repr__(self):
        return f"<Batch(id={self.id}, name='{self.name}', status={self.status}, {self.successful_documents}/{self.total_documents})>"
