from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List

from app.api.dependencies import get_db
from app.services.batch_processor import BatchProcessor
from app.schemas.batch import BatchResponse, BatchCreate, BatchListResponse

router = APIRouter(prefix="/batch", tags=["batch"])


@router.post("/", response_model=BatchResponse, status_code=201)
async def create_batch(
    files: List[UploadFile] = File(...),
    name: str = None,
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db)
):
    """
    Upload multiple PDFs for batch processing.

    The batch will be created immediately, and documents will be processed
    in the background. Poll the batch status endpoint to track progress.
    """
    # Validate all files are PDFs
    for file in files:
        if not file.filename.endswith('.pdf'):
            raise HTTPException(
                status_code=400,
                detail=f"File {file.filename} is not a PDF"
            )

    if len(files) == 0:
        raise HTTPException(status_code=400, detail="No files provided")

    if len(files) > 50:
        raise HTTPException(status_code=400, detail="Maximum 50 files per batch")

    try:
        # Create batch
        processor = BatchProcessor(db)
        batch = await processor.create_batch(files, name)

        # Start processing in background
        if background_tasks:
            background_tasks.add_task(processor.process_batch, batch.id)

        # Get batch with documents for response
        batch_data = processor.get_batch_with_documents(batch.id)

        return {
            "id": batch.id,
            "name": batch.name,
            "total_documents": batch.total_documents,
            "processed_documents": batch.processed_documents,
            "successful_documents": batch.successful_documents,
            "failed_documents": batch.failed_documents,
            "status": batch.status,
            "progress_percentage": batch.progress_percentage,
            "created_at": batch.created_at,
            "started_at": batch.started_at,
            "completed_at": batch.completed_at,
            "documents": batch_data.get("documents", [])
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create batch: {str(e)}"
        )


@router.get("/{batch_id}", response_model=BatchResponse)
def get_batch_status(
    batch_id: int,
    db: Session = Depends(get_db)
):
    """
    Get batch processing status and progress.

    Returns detailed information about batch progress including
    per-document status.
    """
    processor = BatchProcessor(db)
    batch_data = processor.get_batch_with_documents(batch_id)

    if not batch_data:
        raise HTTPException(status_code=404, detail="Batch not found")

    batch = batch_data["batch"]

    return {
        "id": batch.id,
        "name": batch.name,
        "total_documents": batch.total_documents,
        "processed_documents": batch.processed_documents,
        "successful_documents": batch.successful_documents,
        "failed_documents": batch.failed_documents,
        "status": batch.status,
        "progress_percentage": batch.progress_percentage,
        "created_at": batch.created_at,
        "started_at": batch.started_at,
        "completed_at": batch.completed_at,
        "documents": batch_data.get("documents", [])
    }


@router.get("/", response_model=BatchListResponse)
def list_batches(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    List all batches.

    Query Parameters:
    - skip: Number of records to skip (pagination)
    - limit: Maximum number of records to return
    """
    if limit > 100:
        raise HTTPException(status_code=400, detail="Limit cannot exceed 100")

    processor = BatchProcessor(db)
    batches = processor.list_batches(skip, limit)

    batch_responses = []
    for batch in batches:
        batch_responses.append({
            "id": batch.id,
            "name": batch.name,
            "total_documents": batch.total_documents,
            "processed_documents": batch.processed_documents,
            "successful_documents": batch.successful_documents,
            "failed_documents": batch.failed_documents,
            "status": batch.status,
            "progress_percentage": batch.progress_percentage,
            "created_at": batch.created_at,
            "started_at": batch.started_at,
            "completed_at": batch.completed_at,
            "documents": []  # Don't include documents in list view
        })

    return {
        "batches": batch_responses,
        "total": len(batch_responses)
    }


@router.post("/{batch_id}/retry")
def retry_failed_documents(
    batch_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Retry failed documents in a batch.

    This will reprocess all documents that failed during the initial
    batch processing.
    """
    processor = BatchProcessor(db)
    batch = processor.get_batch(batch_id)

    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")

    # Retry in background
    background_tasks.add_task(processor.retry_failed, batch_id)

    return {"message": "Retry started for failed documents"}
