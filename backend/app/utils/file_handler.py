import os
import shutil
from pathlib import Path
from typing import Optional
from fastapi import UploadFile
import uuid

from app.config import settings


async def save_upload_file(upload_file: UploadFile, custom_filename: Optional[str] = None) -> str:
    """
    Save uploaded file to disk.

    Args:
        upload_file: FastAPI UploadFile object
        custom_filename: Optional custom filename (otherwise uses original with UUID)

    Returns:
        Path to saved file
    """
    # Ensure upload directory exists
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    # Generate unique filename
    if custom_filename:
        filename = custom_filename
    else:
        # Add UUID to prevent filename collisions
        file_ext = Path(upload_file.filename).suffix
        unique_id = str(uuid.uuid4())[:8]
        base_name = Path(upload_file.filename).stem
        filename = f"{base_name}_{unique_id}{file_ext}"

    file_path = os.path.join(settings.UPLOAD_DIR, filename)

    # Save file
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(upload_file.file, buffer)
    finally:
        upload_file.file.close()

    return file_path


def delete_file(file_path: str) -> bool:
    """
    Delete a file from disk.

    Args:
        file_path: Path to file

    Returns:
        True if deleted successfully, False otherwise
    """
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False
    except Exception as e:
        print(f"Error deleting file {file_path}: {e}")
        return False


def get_file_size(file_path: str) -> int:
    """
    Get file size in bytes.

    Args:
        file_path: Path to file

    Returns:
        File size in bytes
    """
    try:
        return os.path.getsize(file_path)
    except Exception:
        return 0


def ensure_upload_dir():
    """Ensure upload directory exists."""
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
