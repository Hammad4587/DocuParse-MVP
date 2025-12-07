from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional

from app.api.dependencies import get_db
from app.services.extraction_service import ExtractionService
from app.schemas.document import DocumentResponse, DocumentListResponse
from app.utils.file_handler import save_upload_file

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentResponse, status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db)
):
    """
    Upload a single PDF document.
    Returns document metadata and initiates extraction in background.
    """
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    # Validate file size (50MB max)
    max_size = 50 * 1024 * 1024  # 50MB
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Seek back to start

    if file_size > max_size:
        raise HTTPException(status_code=413, detail="File too large. Maximum size is 50MB")

    if file_size == 0:
        raise HTTPException(status_code=400, detail="File is empty")

    try:
        # Save file
        file_path = await save_upload_file(file)

        # Create document record
        service = ExtractionService(db)
        document = service.create_document(
            filename=file.filename,
            file_path=file_path,
            file_size=file_size
        )

        # Trigger extraction in background
        if background_tasks:
            background_tasks.add_task(service.process_document, document.id)

        return document

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload document: {str(e)}")


@router.get("/", response_model=DocumentListResponse)
def list_documents(
    skip: int = 0,
    limit: int = 100,
    document_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    List all uploaded documents with optional filters.

    Query Parameters:
    - skip: Number of records to skip (pagination)
    - limit: Maximum number of records to return
    - document_type: Filter by type (invoice, receipt, contract, unknown)
    """
    if limit > 100:
        raise HTTPException(status_code=400, detail="Limit cannot exceed 100")

    service = ExtractionService(db)
    documents = service.list_documents(skip, limit, document_type)

    return {
        "documents": documents,
        "total": len(documents)
    }


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    """
    Get a specific document with its extraction results.
    """
    service = ExtractionService(db)
    document = service.get_document(document_id)

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    return document


@router.delete("/{document_id}", status_code=204)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a document and its extraction results.
    Also removes the PDF file from disk.
    """
    service = ExtractionService(db)
    deleted = service.delete_document(document_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="Document not found")

    return None


@router.post("/{document_id}/reprocess", response_model=DocumentResponse)
def reprocess_document(
    document_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Reprocess a document (re-run extraction).
    Useful if extraction failed or to try again with updated prompts.
    """
    service = ExtractionService(db)
    document = service.get_document(document_id)

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    # Trigger reprocessing in background
    background_tasks.add_task(service.process_document, document.id)

    return document
