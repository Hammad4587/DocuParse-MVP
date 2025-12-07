from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session
from typing import Union

from app.api.dependencies import get_db
from app.services.extraction_service import ExtractionService
from app.schemas.extraction import ExtractionUpdate, ExtractionResponse
from app.schemas.invoice import InvoiceExtractionResponse
from app.schemas.receipt import ReceiptExtractionResponse
from app.schemas.contract import ContractExtractionResponse
from app.models.document import DocumentType

router = APIRouter(prefix="/extractions", tags=["extractions"])


@router.get("/{extraction_id}", response_model=ExtractionResponse)
def get_extraction(
    extraction_id: int,
    db: Session = Depends(get_db)
):
    """
    Get extraction results by ID.
    Returns extraction data with confidence scores.
    """
    service = ExtractionService(db)
    extraction = service.get_extraction(extraction_id)

    if not extraction:
        raise HTTPException(status_code=404, detail="Extraction not found")

    return extraction


@router.get("/document/{document_id}", response_model=ExtractionResponse)
def get_extraction_by_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    """
    Get extraction results for a specific document.
    """
    service = ExtractionService(db)
    document = service.get_document(document_id)

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    if not document.extractions:
        raise HTTPException(status_code=404, detail="No extraction found for this document")

    # Return the most recent extraction
    return document.extractions[0]


@router.patch("/{extraction_id}", response_model=ExtractionResponse)
def update_extraction(
    extraction_id: int,
    update: ExtractionUpdate,
    db: Session = Depends(get_db)
):
    """
    Update extraction results (for user corrections).
    Marks fields as manually edited.

    Request body should include:
    - extracted_data: Updated data object
    - edited_fields: List of field names that were edited
    """
    service = ExtractionService(db)

    try:
        extraction = service.update_extraction(
            extraction_id,
            update.extracted_data,
            update.edited_fields
        )
        return extraction
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{extraction_id}/validate", response_model=ExtractionResponse)
def validate_extraction(
    extraction_id: int,
    db: Session = Depends(get_db)
):
    """
    Mark extraction as validated by user.
    Sets is_validated=True and records validation timestamp.
    """
    service = ExtractionService(db)

    try:
        extraction = service.validate_extraction(extraction_id)
        return extraction
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{extraction_id}/export/{format}")
def export_extraction(
    extraction_id: int,
    format: str,
    db: Session = Depends(get_db)
):
    """
    Export extraction results as JSON or CSV.

    Path Parameters:
    - extraction_id: ID of extraction
    - format: 'json' or 'csv'
    """
    if format not in ['json', 'csv']:
        raise HTTPException(status_code=400, detail="Format must be 'json' or 'csv'")

    service = ExtractionService(db)
    extraction = service.get_extraction(extraction_id)

    if not extraction:
        raise HTTPException(status_code=404, detail="Extraction not found")

    # Import export service
    from app.services.export_service import ExportService
    export_service = ExportService(db)

    try:
        if format == 'json':
            content = export_service.export_json(extraction_id)
            media_type = 'application/json'
            filename = f'extraction_{extraction_id}.json'
        else:  # csv
            content = export_service.export_csv(extraction_id)
            media_type = 'text/csv'
            filename = f'extraction_{extraction_id}.csv'

        return Response(
            content=content,
            media_type=media_type,
            headers={'Content-Disposition': f'attachment; filename={filename}'}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")
