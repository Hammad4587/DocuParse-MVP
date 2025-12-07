from typing import Dict, Any, List
from app.services.claude_client import ClaudeClient
from app.models.document import DocumentType


class DocumentClassifier:
    """
    Classifies documents by type using Claude Vision API.
    Determines if document is an invoice, receipt, contract, or unknown.
    """

    def __init__(self):
        self.claude_client = ClaudeClient()
        self.confidence_threshold = 0.7  # Minimum confidence to classify

    def classify(self, image_paths: List[str]) -> Dict[str, Any]:
        """
        Classify document type based on images.

        Args:
            image_paths: List of document page images (usually just first page)

        Returns:
            Dict with document_type, confidence, and reasoning
        """
        # Use only first page for classification to save tokens
        first_page = [image_paths[0]] if image_paths else []

        if not first_page:
            return {
                "document_type": DocumentType.UNKNOWN,
                "confidence": 0.0,
                "reasoning": "No images provided"
            }

        try:
            # Call Claude for classification
            result = self.claude_client.classify_document(first_page)
            classification = result.get("data", {})

            # Parse classification result
            doc_type_str = classification.get("document_type", "unknown").lower()
            confidence = classification.get("confidence", 0.0)
            reasoning = classification.get("reasoning", "")

            # Map to enum
            doc_type = self._map_to_enum(doc_type_str, confidence)

            return {
                "document_type": doc_type,
                "confidence": confidence,
                "reasoning": reasoning
            }

        except Exception as e:
            print(f"Classification error: {e}")
            return {
                "document_type": DocumentType.UNKNOWN,
                "confidence": 0.0,
                "reasoning": f"Classification failed: {str(e)}"
            }

    def _map_to_enum(self, doc_type_str: str, confidence: float) -> DocumentType:
        """
        Map string document type to enum.
        If confidence is too low, return UNKNOWN.

        Args:
            doc_type_str: Document type string from Claude
            confidence: Confidence score

        Returns:
            DocumentType enum
        """
        # Check confidence threshold
        if confidence < self.confidence_threshold:
            return DocumentType.UNKNOWN

        # Map to enum
        type_mapping = {
            "invoice": DocumentType.INVOICE,
            "receipt": DocumentType.RECEIPT,
            "contract": DocumentType.CONTRACT,
            "unknown": DocumentType.UNKNOWN
        }

        return type_mapping.get(doc_type_str, DocumentType.UNKNOWN)
