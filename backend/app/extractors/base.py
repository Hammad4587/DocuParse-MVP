from abc import ABC, abstractmethod
from typing import Dict, Any, List


class BaseExtractor(ABC):
    """
    Abstract base class for document extractors.
    Each document type has its own extractor implementation.
    """

    def __init__(self, claude_client):
        self.claude_client = claude_client

    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the system prompt for this document type."""
        pass

    @abstractmethod
    def get_extraction_prompt(self) -> str:
        """Return the extraction prompt with JSON schema."""
        pass

    @abstractmethod
    def parse_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """Parse and validate Claude's response."""
        pass

    @abstractmethod
    def calculate_confidence(self, data: Dict[str, Any]) -> float:
        """Calculate overall confidence score."""
        pass

    def extract(self, image_paths: List[str]) -> Dict[str, Any]:
        """
        Main extraction method.
        Orchestrates the extraction process.

        Args:
            image_paths: List of paths to document page images

        Returns:
            Dict with extracted data, confidence, and metadata
        """
        # Get prompts
        system_prompt = self.get_system_prompt()
        extraction_prompt = self.get_extraction_prompt()

        # Call Claude API
        response = self.claude_client.analyze_document(
            image_paths,
            extraction_prompt,
            system_prompt
        )

        # Parse and validate
        parsed_data = self.parse_response(response)

        # Calculate confidence
        overall_confidence = self.calculate_confidence(parsed_data)

        return {
            "data": parsed_data,
            "overall_confidence": overall_confidence,
            "raw_response": response.get("raw_response"),
            "usage": response.get("usage")
        }
