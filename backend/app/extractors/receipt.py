from app.extractors.base import BaseExtractor
from app.prompts.receipt import RECEIPT_SYSTEM_PROMPT, RECEIPT_EXTRACTION_PROMPT
from typing import Dict, Any


class ReceiptExtractor(BaseExtractor):
    """
    Extractor for receipt documents.
    Extracts store info, transaction details, items, and payment information.
    """

    def get_system_prompt(self) -> str:
        return RECEIPT_SYSTEM_PROMPT

    def get_extraction_prompt(self) -> str:
        return RECEIPT_EXTRACTION_PROMPT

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

        # Add default confidences for line items if missing
        for item in data.get("line_items", []):
            if "confidence" not in item:
                item["confidence"] = 0.8

        return data

    def calculate_confidence(self, data: Dict[str, Any]) -> float:
        """
        Calculate overall confidence based on field confidences.

        Args:
            data: Extracted data

        Returns:
            Overall confidence score (0.0-1.0)
        """
        field_confidences = data.get("field_confidences", {})

        if not field_confidences:
            # Fallback: use line item confidences
            item_confs = [item.get("confidence", 0.5) for item in data.get("line_items", [])]
            return sum(item_confs) / len(item_confs) if item_confs else 0.5

        # Critical fields for receipts
        critical_fields = ["store_name", "total_amount", "transaction_date"]
        critical_weight = 0.7
        other_weight = 0.3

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
