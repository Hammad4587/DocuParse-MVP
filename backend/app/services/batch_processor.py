from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from fastapi import UploadFile

from app.models.batch import Batch, BatchStatus
from app.models.document import Document, ProcessingStatus
from app.services.extraction_service import ExtractionService
from app.utils.file_handler import save_upload_file


class BatchProcessor:
    """
    Handles batch processing of multiple documents.
    Processes documents sequentially with progress tracking.
    """

    def __init__(self, db: Session, max_workers: int = 3):
        self.db = db
        self.max_workers = max_workers
        self.extraction_service = ExtractionService(db)

    async def create_batch(
        self,
        files: List[UploadFile],
        name: str = None
    ) -> Batch:
        """
        Create a batch and save all uploaded files.

        Args:
            files: List of uploaded PDF files
            name: Optional batch name

        Returns:
            Created Batch instance
        """
        # Create batch record
        batch = Batch(
            name=name or f"Batch {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}",
            total_documents=len(files),
            status=BatchStatus.PENDING
        )
        self.db.add(batch)
        self.db.commit()
        self.db.refresh(batch)

        # Save all files and create document records
        for file in files:
            try:
                # Save file
                file_path = await save_upload_file(file)

                # Get file size
                file.file.seek(0, 2)
                file_size = file.file.tell()
                file.file.seek(0)

                # Create document
                document = Document(
                    filename=file.filename,
                    file_path=file_path,
                    file_size=file_size,
                    mime_type="application/pdf",
                    status=ProcessingStatus.PENDING,
                    batch_id=batch.id
                )
                self.db.add(document)

            except Exception as e:
                print(f"Error saving file {file.filename}: {e}")
                # Continue with other files

        self.db.commit()
        self.db.refresh(batch)

        return batch

    def process_batch(self, batch_id: int):
        """
        Process all documents in a batch.
        Sequential processing with progress updates.

        Args:
            batch_id: ID of batch to process
        """
        batch = self.db.query(Batch).filter(Batch.id == batch_id).first()
        if not batch:
            return

        # Update batch status
        batch.status = BatchStatus.PROCESSING
        batch.started_at = datetime.utcnow()
        self.db.commit()

        # Get all documents in batch
        documents = self.db.query(Document).filter(
            Document.batch_id == batch_id
        ).all()

        if not documents:
            batch.status = BatchStatus.COMPLETED
            batch.completed_at = datetime.utcnow()
            batch.progress_percentage = 100.0
            self.db.commit()
            return

        # Process each document
        for i, document in enumerate(documents):
            try:
                # Update current index and progress
                batch.current_document_index = i
                batch.progress_percentage = (i / len(documents)) * 100
                self.db.commit()

                # Process document
                self.extraction_service.process_document(document.id)

                # Refresh document to get updated status
                self.db.refresh(document)

                # Update batch stats
                batch.processed_documents += 1
                if document.status == ProcessingStatus.COMPLETED:
                    batch.successful_documents += 1
                else:
                    batch.failed_documents += 1

                self.db.commit()

            except Exception as e:
                # Log error and continue
                batch.failed_documents += 1
                batch.processed_documents += 1

                # Add error to batch errors list
                if batch.errors is None:
                    batch.errors = []
                batch.errors.append({
                    "document_id": document.id,
                    "filename": document.filename,
                    "error": str(e)
                })

                self.db.commit()
                print(f"Error processing document {document.id}: {e}")

        # Finalize batch
        batch.status = self._determine_final_status(batch)
        batch.completed_at = datetime.utcnow()
        batch.progress_percentage = 100.0
        self.db.commit()

    def _determine_final_status(self, batch: Batch) -> BatchStatus:
        """
        Determine final batch status based on results.

        Args:
            batch: Batch instance

        Returns:
            Final BatchStatus
        """
        if batch.failed_documents == 0:
            return BatchStatus.COMPLETED
        elif batch.successful_documents == 0:
            return BatchStatus.FAILED
        else:
            return BatchStatus.PARTIALLY_FAILED

    def get_batch(self, batch_id: int) -> Batch:
        """
        Get batch with all documents.

        Args:
            batch_id: Batch ID

        Returns:
            Batch instance or None
        """
        return self.db.query(Batch).filter(Batch.id == batch_id).first()

    def list_batches(self, skip: int = 0, limit: int = 50) -> List[Batch]:
        """
        List all batches.

        Args:
            skip: Number to skip
            limit: Maximum to return

        Returns:
            List of Batch instances
        """
        return self.db.query(Batch).order_by(
            Batch.created_at.desc()
        ).offset(skip).limit(limit).all()

    def retry_failed(self, batch_id: int):
        """
        Retry all failed documents in a batch.

        Args:
            batch_id: Batch ID
        """
        documents = self.db.query(Document).filter(
            Document.batch_id == batch_id,
            Document.status == ProcessingStatus.FAILED
        ).all()

        for document in documents:
            try:
                self.extraction_service.process_document(document.id)
            except Exception as e:
                print(f"Retry failed for document {document.id}: {e}")

    def get_batch_with_documents(self, batch_id: int) -> dict:
        """
        Get batch with detailed document status.

        Args:
            batch_id: Batch ID

        Returns:
            Dict with batch and document details
        """
        batch = self.get_batch(batch_id)
        if not batch:
            return None

        # Get document statuses
        documents = self.db.query(Document).filter(
            Document.batch_id == batch_id
        ).all()

        document_statuses = []
        for doc in documents:
            document_statuses.append({
                "document_id": doc.id,
                "filename": doc.filename,
                "status": doc.status.value,
                "error_message": doc.error_message,
                "progress_percentage": 100.0 if doc.status == ProcessingStatus.COMPLETED else 0.0
            })

        return {
            "batch": batch,
            "documents": document_statuses
        }
