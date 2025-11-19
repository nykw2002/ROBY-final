"""
PDF text extraction service.
Supports both regular PDFs (pdfplumber) and scanned PDFs (Mistral OCR).
"""
import io
import asyncio
from typing import Tuple, Dict
import logging

from .ocr_client import MistralOCRClient

logger = logging.getLogger(__name__)


class PDFExtractor:
    """Handles PDF text extraction with auto-detection of scanned vs. regular PDFs."""

    def __init__(self):
        """Initialize PDF extractor."""
        self.pdfplumber_available = False
        self.ocr_available = False

        # Try to import pdfplumber
        try:
            import pdfplumber
            self.pdfplumber = pdfplumber
            self.pdfplumber_available = True
            logger.info("pdfplumber is available")
        except ImportError:
            logger.warning("pdfplumber not installed. Install with: pip install pdfplumber")

        # Initialize OCR client
        try:
            self.ocr_client = MistralOCRClient()
            self.ocr_available = True
            logger.info("MistralOCR client initialized and available")
        except Exception as e:
            logger.warning(f"MistralOCR client initialization failed: {e}")
            self.ocr_client = None

    def extract_text(self, pdf_bytes: bytes, filename: str) -> Tuple[str, Dict]:
        """
        Extract text from PDF file.
        Auto-detects if PDF is scanned and uses appropriate method.

        Args:
            pdf_bytes: PDF file as bytes
            filename: Original filename

        Returns:
            Tuple of (extracted_text, metadata_dict)
        """
        if not self.pdfplumber_available:
            raise RuntimeError("pdfplumber not installed. Cannot extract PDF text.")

        try:
            # Try text extraction with pdfplumber
            text, metadata = self._extract_with_pdfplumber(pdf_bytes)

            # Check if extraction yielded meaningful text
            if self._is_text_meaningful(text):
                logger.info(f"Successfully extracted text from {filename} using pdfplumber")
                metadata["extraction_method"] = "pdfplumber"
                return text, metadata
            else:
                # Text extraction failed or yielded minimal text
                # Fall back to OCR
                logger.info(f"Text extraction minimal for {filename}, falling back to OCR")
                return self._extract_with_ocr(pdf_bytes, filename)

        except Exception as e:
            logger.error(f"PDF extraction failed for {filename}: {str(e)}")
            raise Exception(f"Failed to extract text from PDF: {str(e)}")

    def _extract_with_pdfplumber(self, pdf_bytes: bytes) -> Tuple[str, Dict]:
        """
        Extract text using pdfplumber.

        Args:
            pdf_bytes: PDF file as bytes

        Returns:
            Tuple of (text, metadata)
        """
        text_parts = []
        metadata = {
            "page_count": 0,
            "extraction_method": "pdfplumber"
        }

        with self.pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            metadata["page_count"] = len(pdf.pages)

            for page_num, page in enumerate(pdf.pages, 1):
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(f"--- Page {page_num} ---\n{page_text}\n")

        full_text = "\n".join(text_parts)
        return full_text, metadata

    def _extract_with_ocr(self, pdf_bytes: bytes, filename: str) -> Tuple[str, Dict]:
        """
        Extract text using OCR (MistralOCR).

        Args:
            pdf_bytes: PDF file as bytes
            filename: Original filename

        Returns:
            Tuple of (text, metadata)
        """
        if not self.ocr_available or not self.ocr_client:
            logger.error(f"OCR extraction requested for {filename} but OCR client not available")
            raise RuntimeError("OCR client not available. Check MistralOCR credentials.")

        try:
            logger.info(f"Starting OCR extraction for {filename}")

            # Run async OCR in sync context
            text = asyncio.run(self.ocr_client.process_ocr(pdf_bytes, filename))

            # Count pages (rough estimate from page separators)
            page_count = text.count("--- Page")

            metadata = {
                "page_count": page_count,
                "extraction_method": "mistral_ocr",
                "character_count": len(text)
            }

            logger.info(f"OCR extraction successful for {filename}: {page_count} pages, {len(text)} chars")

            return text, metadata

        except Exception as e:
            logger.error(f"OCR extraction failed for {filename}: {str(e)}")
            raise Exception(f"OCR extraction failed: {str(e)}")

    def _is_text_meaningful(self, text: str, min_length: int = 50) -> bool:
        """
        Check if extracted text is meaningful.

        Args:
            text: Extracted text
            min_length: Minimum character count to be considered meaningful

        Returns:
            True if text is meaningful, False otherwise
        """
        if not text:
            return False

        # Remove whitespace and check length
        cleaned = text.strip()
        if len(cleaned) < min_length:
            return False

        # Check if text has reasonable word-to-character ratio
        words = cleaned.split()
        if len(words) < 10:  # Less than 10 words
            return False

        return True

    def check_first_page_is_image(self, pdf_bytes: bytes) -> bool:
        """
        Check if the first page of PDF is image-based.
        This is used to decide between pdfplumber and OCR.

        Args:
            pdf_bytes: PDF file as bytes

        Returns:
            True if first page is primarily image-based
        """
        if not self.pdfplumber_available:
            return False

        try:
            with self.pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
                if len(pdf.pages) == 0:
                    return False

                first_page = pdf.pages[0]
                text = first_page.extract_text()

                # If minimal or no text, likely image-based
                return not self._is_text_meaningful(text or "")

        except Exception as e:
            logger.error(f"Error checking first page: {str(e)}")
            return False
