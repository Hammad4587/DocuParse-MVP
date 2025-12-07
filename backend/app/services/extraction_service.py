from sqlalchemy.orm import Session
from typing import Optional, List
import time
from datetime import datetime

from app.models.document import Document, ProcessingStatus, DocumentType
from app.models.extraction import Extraction
from app.services.pdf_processor import PDFProcessor
from app.services.claude_client import ClaudeClient
from app.services.document_classifier import DocumentClassifier
from app.extractors import InvoiceExtractor, ReceiptExtractor, ContractExtractor
from app.schemas.document import DocumentCreate
from app.utils.file_handler import get_file_size


class ExtractionService:
    """
    Main service for document extraction pipeline.
    Orchestrates PDF processing, classification, and data extraction.
    """

    def __init__(self, db: Session):
        self.db = db
        self.pdf_processor = PDFProcessor()
        self.claude_client = ClaudeClient()
        self.classifier = DocumentClassifier()

        # Initialize extractors
        self.extractors = {
            DocumentType.INVOICE: InvoiceExtractor(self.claude_client),
            DocumentType.RECEIPT: ReceiptExtractor(self.claude_client),
            DocumentType.CONTRACT: ContractExtractor(self.claude_client)
        }

    def create_document(self, filename: str, file_path: str, file_size: int, batch_id: Optional[int] = None) -> Document:
        """
        Create a new document record in the database.

        Args:
            filename: Original filename
            file_path: Path to saved file
            file_size: File size in bytes
            batch_id: Optional batch ID

        Returns:
            Created Document instance
        """
        document = Document(
            filename=filename,
            file_path=file_path,
            file_size=file_size,
            mime_type="application/pdf",
            status=ProcessingStatus.PENDING,
            batch_id=batch_id
        )
        self.db.add(document)
        self.db.commit()
        self.db.refresh(document)
        return document

    def process_document(self, document_id: int) -> Document:
        """
        Process a document through the full extraction pipeline:
        1. Convert PDF to images
        2. Classify document type
        3. Extract structured data
        4. Save extraction results

        Args:
            document_id: ID of document to process

        Returns:
            Updated Document instance
        """
        document = self.db.query(Document).filter(Document.id == document_id).first()
        if not document:
            raise Exception(f"Document {document_id} not found")

        # Update status to processing
        document.status = ProcessingStatus.PROCESSING
        self.db.commit()

        image_paths = []
        start_time = time.time()

        try:
            # Step 1: Convert PDF to images
            image_paths = self.pdf_processor.convert_to_images(document.file_path)

            if not image_paths:
                raise Exception("Failed to convert PDF to images")

            # Step 2: Classify document type
            classification = self.classifier.classify(image_paths)
            document.document_type = classification["document_type"]
            document.type_confidence = classification["confidence"]
            self.db.commit()

            # Step 3: Extract data based on document type
            if document.document_type == DocumentType.UNKNOWN:
                # Don't extract if type is unknown
                document.status = ProcessingStatus.COMPLETED
                document.processed_at = datetime.utcnow()
                document.error_message = "Document type could not be determined"
                self.db.commit()
                return document

            # Get appropriate extractor
            extractor = self.extractors.get(document.document_type)
            if not extractor:
                raise Exception(f"No extractor available for {document.document_type}")

            # Perform extraction
            extraction_result = extractor.extract(image_paths)

            # Calculate processing time
            processing_time = time.time() - start_time

            # Step 4: Save extraction results
            extraction = Extraction(
                document_id=document.id,
                extracted_data=extraction_result["data"],
                field_confidences=extraction_result["data"].get("field_confidences", {}),
                overall_confidence=extraction_result["overall_confidence"],
                processing_time=processing_time,
                extraction_version="1.0"
            )
            self.db.add(extraction)

            # Update document status
            document.status = ProcessingStatus.COMPLETED
            document.processed_at = datetime.utcnow()

            self.db.commit()

            return document

        except Exception as e:
            # Handle errors
            document.status = ProcessingStatus.FAILED
            document.error_message = str(e)
            document.processed_at = datetime.utcnow()
            self.db.commit()
            print(f"Error processing document {document_id}: {e}")
            raise

        finally:
            # Clean up temporary image files
            if image_paths:
                self.pdf_processor.cleanup_images(image_paths)

    def get_document(self, document_id: int) -> Optional[Document]:
        """
        Get document by ID with its extraction.

        Args:
            document_id: Document ID

        Returns:
            Document instance or None
        """
        return self.db.query(Document).filter(Document.id == document_id).first()

    def list_documents(
        self,
        skip: int = 0,
        limit: int = 100,
        document_type: Optional[str] = None
    ) -> List[Document]:
        """
        List documents with optional filtering.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return
            document_type: Optional filter by document type

        Returns:
            List of Document instances
        """
        query = self.db.query(Document)

        if document_type:
            try:
                doc_type_enum = DocumentType(document_type)
                query = query.filter(Document.document_type == doc_type_enum)
            except ValueError:
                pass  # Invalid type, ignore filter

        return query.order_by(Document.uploaded_at.desc()).offset(skip).limit(limit).all()

    def delete_document(self, document_id: int) -> bool:
        """
        Delete document and its extraction.

        Args:
            document_id: Document ID

        Returns:
            True if deleted, False if not found
        """
        document = self.db.query(Document).filter(Document.id == document_id).first()
        if not document:
            return False

        # Delete file from disk
        from app.utils.file_handler import delete_file
        delete_file(document.file_path)

        # Delete from database (cascades to extractions)
        self.db.delete(document)
        self.db.commit()

        return True

    def get_extraction(self, extraction_id: int) -> Optional[Extraction]:
        """
        Get extraction by ID.

        Args:
            extraction_id: Extraction ID

        Returns:
            Extraction instance or None
        """
        return self.db.query(Extraction).filter(Extraction.id == extraction_id).first()

    def update_extraction(self, extraction_id: int, updated_data: dict, edited_fields: list) -> Extraction:
        """
        Update extraction with user edits.

        Args:
            extraction_id: Extraction ID
            updated_data: New extracted data
            edited_fields: List of field names that were edited

        Returns:
            Updated Extraction instance
        """
        extraction = self.db.query(Extraction).filter(Extraction.id == extraction_id).first()
        if not extraction:
            raise Exception(f"Extraction {extraction_id} not found")

        extraction.extracted_data = updated_data
        extraction.has_manual_edits = True
        extraction.edited_fields = edited_fields
        extraction.updated_at = datetime.utcnow()

        self.db.commit()
        self.db.refresh(extraction)

        return extraction

    def validate_extraction(self, extraction_id: int) -> Extraction:
        """
        Mark extraction as validated by user.

        Args:
            extraction_id: Extraction ID

        Returns:
            Updated Extraction instance
        """
        extraction = self.db.query(Extraction).filter(Extraction.id == extraction_id).first()
        if not extraction:
            raise Exception(f"Extraction {extraction_id} not found")

        extraction.is_validated = True
        extraction.validated_at = datetime.utcnow()

        self.db.commit()
        self.db.refresh(extraction)

        return extraction
