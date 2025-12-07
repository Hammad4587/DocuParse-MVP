from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, JSON, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class Extraction(Base):
    """Extraction model for storing extracted document data"""

    __tablename__ = "extractions"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)

    # Extracted data stored as JSON
    extracted_data = Column(JSON, nullable=False)

    # Field-level confidence scores
    field_confidences = Column(JSON)  # {"field_name": confidence_score}

    # Overall extraction quality
    overall_confidence = Column(Float)

    # Validation status
    is_validated = Column(Boolean, default=False)
    validated_at = Column(DateTime, nullable=True)

    # User edits tracking
    has_manual_edits = Column(Boolean, default=False)
    edited_fields = Column(JSON)  # List of field names that were edited

    # Metadata
    extraction_version = Column(String, default="1.0")  # Track which prompt/model version
    processing_time = Column(Float)  # Time in seconds

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    document = relationship("Document", back_populates="extractions")

    def __repr__(self):
        return f"<Extraction(id={self.id}, document_id={self.document_id}, confidence={self.overall_confidence:.2f})>"
