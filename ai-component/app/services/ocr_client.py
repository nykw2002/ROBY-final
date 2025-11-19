"""
Mistral OCR Client for processing scanned PDFs via GSK's API Gateway.

This client handles OAuth2 authentication with PingFederate and provides
OCR capabilities for extracting text from scanned PDF documents.
"""

import os
import base64
import httpx
import logging
from typing import Optional
from mistralai import Mistral
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)


class MistralOCRClient:
    """Client for OCR processing using Mistral via Kong Gateway with OAuth2 authentication."""

    def __init__(
        self,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        ping_fed_url: Optional[str] = None,
        mistral_ocr_endpoint: Optional[str] = None
    ):
        """
        Initialize Mistral OCR client.

        Args:
            client_id: OAuth2 client ID (defaults to KGW_CLIENT_ID env var)
            client_secret: OAuth2 client secret (defaults to KGW_CLIENT_SECRET env var)
            ping_fed_url: PingFederate token URL (defaults to PING_FED_URL env var)
            mistral_ocr_endpoint: Mistral OCR endpoint (defaults to MISTRAL_OCR_ENDPOINT env var)
        """
        self.client_id = client_id or os.getenv("KGW_CLIENT_ID")
        self.client_secret = client_secret or os.getenv("KGW_CLIENT_SECRET")
        self.ping_fed_url = ping_fed_url or os.getenv(
            "PING_FED_URL",
            "https://federation-qa.gsk.com/as/token.oauth2"
        )
        self.mistral_ocr_endpoint = mistral_ocr_endpoint or os.getenv(
            "MISTRAL_OCR_ENDPOINT",
            "https://dev.api.gsk.com/co/gsc/devtest/mistralocr2503hu/us6"
        )

        if not self.client_id or not self.client_secret:
            raise ValueError(
                "Missing credentials. Set KGW_CLIENT_ID and KGW_CLIENT_SECRET "
                "environment variables or pass them to constructor."
            )

        logger.info("MistralOCRClient initialized")

    async def _on_request_start(self, request):
        """Hook to add OAuth2 token to requests before they're sent."""
        data = {
            "client_secret": self.client_secret,
            "grant_type": "client_credentials",
            "client_id": self.client_id,
        }

        logger.info("Fetching access token from PingFederate for OCR")
        async with httpx.AsyncClient(verify=False) as client:
            response = await client.post(self.ping_fed_url, data=data)
            response.raise_for_status()
            response_json = response.json()
            access_token = response_json.get("access_token")

        if not access_token:
            raise ValueError("Failed to retrieve access token for OCR")

        request.headers["Authorization"] = "Bearer " + access_token
        logger.info(f"Starting OCR request to {request.url}")
        return request

    def _encode_pdf_bytes(self, pdf_bytes: bytes) -> str:
        """
        Encode PDF bytes to base64 string.

        Args:
            pdf_bytes: Raw PDF bytes

        Returns:
            Base64-encoded string
        """
        return base64.b64encode(pdf_bytes).decode('utf-8')

    async def process_ocr(self, pdf_bytes: bytes, filename: str = "document.pdf") -> str:
        """
        Process OCR on PDF bytes and return extracted text.

        Args:
            pdf_bytes: Raw PDF bytes to process
            filename: Original filename (for logging purposes)

        Returns:
            Extracted text as string with page separators
        """
        try:
            logger.info(f"Starting OCR processing for {filename}")

            # Create Mistral client with OAuth hook
            client = Mistral(
                server_url=self.mistral_ocr_endpoint,
                async_client=httpx.AsyncClient(
                    verify=False,
                    event_hooks={"request": [self._on_request_start]}
                )
            )

            # Encode PDF to base64
            base64_pdf = self._encode_pdf_bytes(pdf_bytes)
            logger.info(f"PDF encoded to base64 ({len(base64_pdf)} chars)")

            # Call Mistral OCR API
            ocr_response = await client.ocr.process_async(
                model="mistral-ocr-2503",
                document={
                    "type": "document_url",
                    "document_url": f"data:application/pdf;base64,{base64_pdf}"
                },
                include_image_base64=False  # We don't need images for text extraction
            )

            logger.info(f"OCR processing completed for {filename}")

            # Extract markdown text from all pages
            markdown_content = []
            page_count = 0

            if hasattr(ocr_response, 'pages') and ocr_response.pages:
                for i, page in enumerate(ocr_response.pages, 1):
                    page_count += 1
                    page_markdown = ""

                    # Try to get markdown first, fall back to text
                    if hasattr(page, 'markdown') and page.markdown:
                        page_markdown = page.markdown
                    elif hasattr(page, 'text') and page.text:
                        page_markdown = page.text

                    if page_markdown:
                        markdown_content.append(f"--- Page {i} ---\n{page_markdown}")

            # Combine all pages
            full_text = "\n\n".join(markdown_content)

            logger.info(f"OCR extracted {page_count} pages, {len(full_text)} characters")

            return full_text

        except Exception as e:
            logger.error(f"OCR processing failed for {filename}: {e}")
            raise Exception(f"OCR processing failed: {str(e)}")
