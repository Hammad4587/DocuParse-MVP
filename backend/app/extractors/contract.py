from app.extractors.base import BaseExtractor
from app.prompts.contract import CONTRACT_SYSTEM_PROMPT, CONTRACT_EXTRACTION_PROMPT
from typing import Dict, Any


class ContractExtractor(BaseExtractor):
    """
    Extractor for contract documents.
    Extracts parties, dates, terms, and signatories.
    """

    def get_system_prompt(self) -> str:
        return CONTRACT_SYSTEM_PROMPT

    def get_extraction_prompt(self) -> str:
        return CONTRACT_EXTRACTION_PROMPT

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
        for party in data.get("parties", []):
            if "confidence" not in party:
                party["confidence"] = 0.8

        for term in data.get("key_terms", []):
            if "confidence" not in term:
                term["confidence"] = 0.8

        for signatory in data.get("signatories", []):
            if "confidence" not in signatory:
                signatory["confidence"] = 0.8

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

        # Also consider nested object confidences
        party_confs = [party.get("confidence", 0.5) for party in data.get("parties", [])]
        term_confs = [term.get("confidence", 0.5) for term in data.get("key_terms", [])]
        signatory_confs = [sig.get("confidence", 0.5) for sig in data.get("signatories", [])]

        all_confs = []

        # Add field-level confidences
        all_confs.extend(field_confidences.values())

        # Add nested object confidences
        all_confs.extend(party_confs)
        all_confs.extend(term_confs)
        all_confs.extend(signatory_confs)

        if not all_confs:
            return 0.5

        # Simple average of all confidences
        return sum(all_confs) / len(all_confs)
