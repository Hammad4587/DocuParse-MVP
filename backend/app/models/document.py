from sqlalchemy import Column, Integer, String, DateTime, Enum, Float, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base


class DocumentType(str, enum.Enum):
    """Enum for document types"""
    INVOICE = "invoice"
    RECEIPT = "receipt"
    CONTRACT = "contract"
    UNKNOWN = "unknown"


class ProcessingStatus(str, enum.Enum):
    """Enum for processing status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Document(Base):
    """Document model for uploaded PDF files"""

    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size = Column(Integer)  # in bytes
    mime_type = Column(String, default="application/pdf")

    # Document classification
    document_type = Column(Enum(DocumentType), default=DocumentType.UNKNOWN)
    type_confidence = Column(Float)  # Confidence of type detection

    # Processing status
    status = Column(Enum(ProcessingStatus), default=ProcessingStatus.PENDING)
    error_message = Column(String, nullable=True)

    # Timestamps
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime, nullable=True)

    # Relationships
    extractions = relationship("Extraction", back_populates="document", cascade="all, delete-orphan")
    batch_id = Column(Integer, ForeignKey("batches.id"), nullable=True)
    batch = relationship("Batch", back_populates="documents")

    def __repr__(self):
        return f"<Document(id={self.id}, filename='{self.filename}', type={self.document_type}, status={self.status})>"
