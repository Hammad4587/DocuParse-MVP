from sqlalchemy.orm import Session
import json
import csv
import io
from typing import Dict, Any

from app.models.extraction import Extraction
from app.models.document import DocumentType


class ExportService:
    """
    Service for exporting extraction results to various formats.
    Supports JSON and CSV export.
    """

    def __init__(self, db: Session):
        self.db = db

    def export_json(self, extraction_id: int) -> str:
        """
        Export extraction as pretty-printed JSON.

        Args:
            extraction_id: Extraction ID

        Returns:
            JSON string
        """
        extraction = self.db.query(Extraction).filter(
            Extraction.id == extraction_id
        ).first()

        if not extraction:
            raise Exception(f"Extraction {extraction_id} not found")

        # Build export object
        export_data = {
            "extraction_id": extraction.id,
            "document_id": extraction.document_id,
            "document_type": extraction.document.document_type.value,
            "overall_confidence": extraction.overall_confidence,
            "is_validated": extraction.is_validated,
            "has_manual_edits": extraction.has_manual_edits,
            "data": extraction.extracted_data,
            "field_confidences": extraction.field_confidences,
            "processing_time": extraction.processing_time,
            "created_at": extraction.created_at.isoformat(),
            "updated_at": extraction.updated_at.isoformat()
        }

        return json.dumps(export_data, indent=2, default=str)

    def export_csv(self, extraction_id: int) -> str:
        """
        Export extraction as CSV.
        Flattens nested structures for CSV format.

        Args:
            extraction_id: Extraction ID

        Returns:
            CSV string
        """
        extraction = self.db.query(Extraction).filter(
            Extraction.id == extraction_id
        ).first()

        if not extraction:
            raise Exception(f"Extraction {extraction_id} not found")

        # Create CSV in memory
        output = io.StringIO()

        # Different CSV format based on document type
        doc_type = extraction.document.document_type

        if doc_type == DocumentType.INVOICE:
            self._export_invoice_csv(extraction, output)
        elif doc_type == DocumentType.RECEIPT:
            self._export_receipt_csv(extraction, output)
        elif doc_type == DocumentType.CONTRACT:
            self._export_contract_csv(extraction, output)
        else:
            # Generic export for unknown types
            self._export_generic_csv(extraction, output)

        return output.getvalue()

    def _export_invoice_csv(self, extraction: Extraction, output: io.StringIO):
        """Export invoice as CSV with line items."""
        data = extraction.extracted_data
        writer = csv.writer(output)

        # Header information
        writer.writerow(["Invoice Information"])
        writer.writerow(["Field", "Value", "Confidence"])
        writer.writerow(["Invoice Number", data.get("invoice_number"), data.get("field_confidences", {}).get("invoice_number")])
        writer.writerow(["Invoice Date", data.get("invoice_date"), data.get("field_confidences", {}).get("invoice_date")])
        writer.writerow(["Due Date", data.get("due_date"), data.get("field_confidences", {}).get("due_date")])

        # Vendor info
        vendor = data.get("vendor", {})
        writer.writerow([])
        writer.writerow(["Vendor Information"])
        writer.writerow(["Vendor Name", vendor.get("name"), vendor.get("confidence")])
        writer.writerow(["Vendor Address", vendor.get("address"), ""])
        writer.writerow(["Vendor Phone", vendor.get("phone"), ""])
        writer.writerow(["Vendor Email", vendor.get("email"), ""])

        # Line items
        writer.writerow([])
        writer.writerow(["Line Items"])
        writer.writerow(["Description", "Quantity", "Unit Price", "Amount", "Confidence"])

        for item in data.get("line_items", []):
            writer.writerow([
                item.get("description"),
                item.get("quantity"),
                item.get("unit_price"),
                item.get("amount"),
                item.get("confidence")
            ])

        # Totals
        writer.writerow([])
        writer.writerow(["Totals"])
        writer.writerow(["Subtotal", data.get("subtotal")])
        writer.writerow(["Tax", data.get("tax_amount")])
        writer.writerow(["Total", data.get("total_amount")])

    def _export_receipt_csv(self, extraction: Extraction, output: io.StringIO):
        """Export receipt as CSV."""
        data = extraction.extracted_data
        writer = csv.writer(output)

        # Header information
        writer.writerow(["Receipt Information"])
        writer.writerow(["Field", "Value", "Confidence"])
        writer.writerow(["Store Name", data.get("store_name"), data.get("field_confidences", {}).get("store_name")])
        writer.writerow(["Store Location", data.get("store_location"), ""])
        writer.writerow(["Transaction Date", data.get("transaction_date"), data.get("field_confidences", {}).get("transaction_date")])
        writer.writerow(["Payment Method", data.get("payment_method"), ""])
        writer.writerow(["Receipt Number", data.get("receipt_number"), ""])

        # Line items
        writer.writerow([])
        writer.writerow(["Items"])
        writer.writerow(["Description", "Quantity", "Price", "Confidence"])

        for item in data.get("line_items", []):
            writer.writerow([
                item.get("description"),
                item.get("quantity", 1),
                item.get("price"),
                item.get("confidence")
            ])

        # Totals
        writer.writerow([])
        writer.writerow(["Totals"])
        writer.writerow(["Subtotal", data.get("subtotal")])
        writer.writerow(["Tax", data.get("tax_amount")])
        writer.writerow(["Total", data.get("total_amount")])

    def _export_contract_csv(self, extraction: Extraction, output: io.StringIO):
        """Export contract as CSV."""
        data = extraction.extracted_data
        writer = csv.writer(output)

        # Header information
        writer.writerow(["Contract Information"])
        writer.writerow(["Field", "Value"])
        writer.writerow(["Contract Type", data.get("contract_type")])
        writer.writerow(["Contract Title", data.get("contract_title")])
        writer.writerow(["Effective Date", data.get("effective_date")])
        writer.writerow(["Expiration Date", data.get("expiration_date")])
        writer.writerow(["Contract Value", data.get("contract_value")])

        # Parties
        writer.writerow([])
        writer.writerow(["Parties"])
        writer.writerow(["Name", "Role", "Address", "Confidence"])

        for party in data.get("parties", []):
            writer.writerow([
                party.get("name"),
                party.get("role"),
                party.get("address"),
                party.get("confidence")
            ])

        # Key terms
        writer.writerow([])
        writer.writerow(["Key Terms"])
        writer.writerow(["Type", "Description", "Confidence"])

        for term in data.get("key_terms", []):
            writer.writerow([
                term.get("term_type"),
                term.get("description"),
                term.get("confidence")
            ])

        # Signatories
        writer.writerow([])
        writer.writerow(["Signatories"])
        writer.writerow(["Name", "Title", "Date Signed", "Confidence"])

        for sig in data.get("signatories", []):
            writer.writerow([
                sig.get("name"),
                sig.get("title"),
                sig.get("date_signed"),
                sig.get("confidence")
            ])

    def _export_generic_csv(self, extraction: Extraction, output: io.StringIO):
        """Generic CSV export for unknown document types."""
        data = extraction.extracted_data
        writer = csv.writer(output)

        writer.writerow(["Extraction Data"])
        writer.writerow(["Field", "Value"])

        # Flatten dictionary for CSV
        for key, value in data.items():
            if isinstance(value, (dict, list)):
                writer.writerow([key, json.dumps(value)])
            else:
                writer.writerow([key, value])
