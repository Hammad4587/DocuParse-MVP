from pdf2image import convert_from_path
from typing import List
import os
from pathlib import Path
import tempfile
from PyPDF2 import PdfReader

from app.config import settings


class PDFProcessor:
    """
    Handles PDF to image conversion using pdf2image.
    Converts PDF pages to images for Claude Vision API.
    """

    def __init__(self):
        self.dpi = 200  # Good balance between quality and file size
        self.output_format = 'JPEG'
        self.quality = 85  # JPEG compression quality

    def convert_to_images(self, pdf_path: str) -> List[str]:
        """
        Convert PDF pages to images.

        Args:
            pdf_path: Path to PDF file

        Returns:
            List of paths to generated image files
        """
        # Create temp directory for images
        temp_dir = tempfile.mkdtemp(dir=settings.UPLOAD_DIR)

        try:
            # Convert PDF to images
            images = convert_from_path(
                pdf_path,
                dpi=self.dpi,
                output_folder=temp_dir,
                fmt=self.output_format.lower(),
                thread_count=4  # Parallel processing for faster conversion
            )

            # Save images and collect paths
            image_paths = []
            for i, image in enumerate(images):
                image_path = os.path.join(temp_dir, f'page_{i + 1}.jpg')
                image.save(image_path, self.output_format, quality=self.quality, optimize=True)
                image_paths.append(image_path)

            return image_paths

        except Exception as e:
            # Clean up temp directory on error
            self.cleanup_images([temp_dir])
            raise Exception(f"Failed to convert PDF to images: {str(e)}")

    def get_page_count(self, pdf_path: str) -> int:
        """
        Get number of pages in PDF without full conversion.

        Args:
            pdf_path: Path to PDF file

        Returns:
            Number of pages
        """
        try:
            reader = PdfReader(pdf_path)
            return len(reader.pages)
        except Exception as e:
            raise Exception(f"Failed to read PDF: {str(e)}")

    def cleanup_images(self, image_paths: List[str]):
        """
        Clean up temporary image files and directories.

        Args:
            image_paths: List of image file paths to delete
        """
        if not image_paths:
            return

        for image_path in image_paths:
            try:
                if os.path.isfile(image_path):
                    os.remove(image_path)
            except Exception as e:
                print(f"Warning: Failed to delete {image_path}: {e}")

        # Try to remove the directory
        try:
            temp_dir = os.path.dirname(image_paths[0])
            if os.path.isdir(temp_dir):
                os.rmdir(temp_dir)
        except Exception as e:
            print(f"Warning: Failed to remove temp directory: {e}")

    def validate_pdf(self, file_path: str) -> bool:
        """
        Validate that file is a valid PDF.

        Args:
            file_path: Path to file

        Returns:
            True if valid PDF, False otherwise
        """
        try:
            reader = PdfReader(file_path)
            return len(reader.pages) > 0
        except Exception:
            return False
