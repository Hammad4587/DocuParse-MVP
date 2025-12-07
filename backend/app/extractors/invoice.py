from app.extractors.base import BaseExtractor
from app.prompts.invoice import INVOICE_SYSTEM_PROMPT, INVOICE_EXTRACTION_PROMPT
from typing import Dict, Any


class InvoiceExtractor(BaseExtractor):
    """
    Extractor for invoice documents.
    Extracts invoice number, dates, vendor info, line items, and totals.
    """

    def get_system_prompt(self) -> str:
        return INVOICE_SYSTEM_PROMPT

    def get_extraction_prompt(self) -> str:
        return INVOICE_EXTRACTION_PROMPT

    def parse_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse Claude's response and ensure required fields are present.

        Args:
            response: Response from Claude API

        Returns:
            Parsed and validated data
        """
        data = response["data"]

        # Ensure field_confidences exists
        if "field_confidences" not in data:
            data["field_confidences"] = {}

        # Add default confidences for nested objects if missing
        if "vendor" in data and "confidence" not in data["vendor"]:
            data["vendor"]["confidence"] = 0.8

        for item in data.get("line_items", []):
            if "confidence" not in item:
                item["confidence"] = 0.8

        return data

    def calculate_confidence(self, data: Dict[str, Any]) -> float:
        """
        Calculate overall confidence based on field confidences.
        Critical fields are weighted more heavily.

        Args:
            data: Extracted data

        Returns:
            Overall confidence score (0.0-1.0)
        """
        field_confidences = data.get("field_confidences", {})

        if not field_confidences:
            # Fallback: use vendor and line item confidences
            vendor_conf = data.get("vendor", {}).get("confidence", 0.5)
            item_confs = [item.get("confidence", 0.5) for item in data.get("line_items", [])]
            avg_item_conf = sum(item_confs) / len(item_confs) if item_confs else 0.5
            return (vendor_conf + avg_item_conf) / 2

        # Weight critical fields more heavily
        critical_fields = ["invoice_number", "total_amount", "invoice_date"]
        critical_weight = 0.6
        other_weight = 0.4

        # Calculate critical fields average
        critical_scores = [
            field_confidences.get(field, 0.5)
            for field in critical_fields
            if field in field_confidences
        ]
        critical_conf = sum(critical_scores) / len(critical_scores) if critical_scores else 0.5

        # Calculate other fields average
        other_scores = [
            score for field, score in field_confidences.items()
            if field not in critical_fields
        ]
        other_conf = sum(other_scores) / len(other_scores) if other_scores else 0.5

        # Weighted average
        return critical_conf * critical_weight + other_conf * other_weight
