"""
File loading utilities for reading PDF files from paths.
Supports both local filesystem and cloud storage (future).
"""
import os
import logging
from typing import Dict

logger = logging.getLogger(__name__)


class FileLoader:
    """Handles loading PDF files from various sources."""

    def __init__(self):
        """Initialize the file loader."""
        pass

    def load_pdf_file(self, file_path: str, filename: str) -> bytes:
        """
        Load PDF file from a given path.

        For local development: Reads from filesystem
        For production: Could read from S3, Azure Blob, etc.

        Args:
            file_path: Path to the PDF file (local path or URL)
            filename: Original filename for logging

        Returns:
            PDF file content as bytes

        Raises:
            FileNotFoundError: If file doesn't exist
            Exception: For other read errors
        """
        try:
            # Check if path is absolute, if not make it absolute
            if not os.path.isabs(file_path):
                # For relative paths, resolve from current directory
                file_path = os.path.abspath(file_path)

            logger.info(f"Loading PDF '{filename}' from path: {file_path}")

            # Check if file exists
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"PDF file not found: {file_path}")

            # Read PDF file as bytes
            with open(file_path, 'rb') as f:
                pdf_bytes = f.read()

            file_size = len(pdf_bytes)
            logger.info(
                f"Successfully loaded PDF '{filename}': {file_size} bytes "
                f"({file_size // 1024}KB)"
            )

            return pdf_bytes

        except FileNotFoundError:
            logger.error(f"PDF file not found: {file_path}")
            raise
        except Exception as e:
            logger.error(f"Failed to load PDF {file_path}: {str(e)}")
            raise Exception(f"Failed to load PDF {filename}: {str(e)}")

    def load_multiple_pdf_files(self, file_references: list[dict]) -> Dict[str, bytes]:
        """
        Load multiple PDF files from their paths.

        Args:
            file_references: List of dicts with 'filename' and 'file_path'

        Returns:
            Dict mapping filename to PDF bytes

        Raises:
            Exception: If any file fails to load
        """
        pdfs_bytes = {}
        total_size = 0

        for file_ref in file_references:
            filename = file_ref.get("filename", "unknown")
            file_path = file_ref.get("file_path")

            if not file_path:
                raise ValueError(f"No file_path provided for {filename}")

            # Load the PDF file
            pdf_bytes = self.load_pdf_file(file_path, filename)
            pdfs_bytes[filename] = pdf_bytes
            total_size += len(pdf_bytes)

        logger.info(
            f"Loaded {len(pdfs_bytes)} PDF file(s), "
            f"total size: {total_size} bytes ({total_size // 1024}KB)"
        )

        return pdfs_bytes


# TODO: For production, extend this class to support cloud storage
# Example methods for future:
#
# def load_from_s3(self, s3_url: str) -> bytes:
#     """Load PDF from AWS S3."""
#     pass
#
# def load_from_azure_blob(self, blob_url: str) -> bytes:
#     """Load PDF from Azure Blob Storage."""
#     pass
#
# def load_from_gcs(self, gcs_url: str) -> bytes:
#     """Load PDF from Google Cloud Storage."""
#     pass
