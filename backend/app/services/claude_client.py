import anthropic
import base64
from typing import Dict, Any, List
from PIL import Image
import io
import json
import re

from app.config import settings


class ClaudeClient:
    """
    Wrapper for Claude API with vision capabilities.
    Handles image encoding, prompt construction, and response parsing.
    """

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = "claude-3-5-sonnet-20241022"
        self.max_image_dimension = 1568  # Claude's recommended max dimension

    def encode_image(self, image_path: str) -> Dict[str, str]:
        """
        Encode image to base64 for Claude API.
        Supports JPEG and PNG, automatically resizes if too large.

        Args:
            image_path: Path to image file

        Returns:
            Dict with image data for Claude API
        """
        with Image.open(image_path) as img:
            # Convert to RGB if necessary
            if img.mode != 'RGB':
                img = img.convert('RGB')

            # Resize if too large (Claude API limits)
            if max(img.size) > self.max_image_dimension:
                img.thumbnail((self.max_image_dimension, self.max_image_dimension), Image.LANCZOS)

            # Encode to base64
            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=85)
            image_data = base64.b64encode(buffer.getvalue()).decode('utf-8')

            return {
                "type": "base64",
                "media_type": "image/jpeg",
                "data": image_data
            }

    def analyze_document(
        self,
        image_paths: List[str],
        prompt: str,
        system_prompt: str = None,
        max_tokens: int = 4096
    ) -> Dict[str, Any]:
        """
        Send images to Claude with a prompt and return structured response.

        Args:
            image_paths: List of paths to image files (multiple pages)
            prompt: The extraction prompt
            system_prompt: Optional system prompt for behavior control
            max_tokens: Maximum tokens in response

        Returns:
            Dict with parsed response data and metadata
        """
        # Build content with images
        content = []

        # Add all images
        for image_path in image_paths:
            content.append({
                "type": "image",
                "source": self.encode_image(image_path)
            })

        # Add text prompt
        content.append({
            "type": "text",
            "text": prompt
        })

        # Make API call
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=system_prompt if system_prompt else "",
                messages=[{
                    "role": "user",
                    "content": content
                }]
            )

            # Parse response
            response_text = message.content[0].text

            # Extract JSON from response (Claude may wrap it in markdown)
            json_data = self._extract_json(response_text)

            return {
                "data": json_data,
                "raw_response": response_text,
                "usage": {
                    "input_tokens": message.usage.input_tokens,
                    "output_tokens": message.usage.output_tokens
                }
            }

        except Exception as e:
            raise Exception(f"Claude API error: {str(e)}")

    def _extract_json(self, response_text: str) -> Dict[str, Any]:
        """
        Extract JSON from Claude's response.
        Handles cases where JSON is wrapped in markdown code blocks.

        Args:
            response_text: Raw response from Claude

        Returns:
            Parsed JSON data
        """
        # Try to find JSON in markdown code block
        json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        else:
            # Try to find JSON without code block
            json_str = response_text.strip()

        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse JSON from Claude response: {str(e)}\nResponse: {response_text[:500]}")

    def classify_document(self, image_paths: List[str]) -> Dict[str, Any]:
        """
        Classify document type using Claude.

        Args:
            image_paths: List of image paths (typically just first page)

        Returns:
            Dict with document_type, confidence, and reasoning
        """
        from app.prompts.classifier import CLASSIFICATION_PROMPT, CLASSIFICATION_SYSTEM

        return self.analyze_document(
            image_paths,
            CLASSIFICATION_PROMPT,
            CLASSIFICATION_SYSTEM,
            max_tokens=1024  # Classification doesn't need many tokens
        )
