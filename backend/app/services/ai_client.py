"""
AI Client service for communicating with the AI Component.
"""
import os
import uuid
import httpx
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class AIClient:
    """Client for communicating with the AI Component microservice."""

    def __init__(self, ai_service_url: str = None):
        """
        Initialize AI client.

        Args:
            ai_service_url: URL of the AI component service
        """
        self.ai_service_url = ai_service_url or os.getenv(
            'AI_SERVICE_URL',
            'http://localhost:8001'
        )
        self.timeout = 300.0  # 5 minutes timeout for AI operations
        logger.info(f"AI Client initialized with URL: {self.ai_service_url}")

    async def analyze(
        self,
        element_name: str,
        file_type: str,
        prompt: str,
        file_references: List[Dict[str, str]],
        formatting_instructions: str = None
    ) -> Dict:
        """
        Send analysis request to AI component.

        Args:
            element_name: Name of the template element
            file_type: Type of file (PPR-Rx or PPR-Vx)
            prompt: User's custom prompt
            file_references: List of file reference dicts with 'filename' and 'file_path'
            formatting_instructions: Optional formatting instructions

        Returns:
            Dict with analysis results (answer and metrics)
        """
        request_id = str(uuid.uuid4())

        payload = {
            "request_id": request_id,
            "element_name": element_name,
            "file_type": file_type,
            "prompt": prompt,
            "formatting_instructions": formatting_instructions,
            "files": [
                {
                    "filename": f["filename"],
                    "file_path": f["file_path"],
                    "metadata": f.get("metadata", {})
                }
                for f in file_references
            ],
            "request_type": "analysis"
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                logger.info(f"Sending analysis request {request_id} to AI component")
                response = await client.post(
                    f"{self.ai_service_url}/analyze",
                    json=payload
                )
                response.raise_for_status()

                result = response.json()
                logger.info(f"Analysis completed for request {request_id}")
                return result

        except httpx.TimeoutException:
            logger.error(f"Analysis timeout for request {request_id}")
            raise Exception("AI analysis timed out")
        except httpx.HTTPError as e:
            logger.error(f"AI analysis failed: {str(e)}")
            raise Exception(f"AI analysis failed: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error in analysis: {str(e)}")
            raise Exception(f"Analysis error: {str(e)}")

    async def evaluate(
        self,
        question: str,
        answer: str,
        source_documents: List[Dict[str, str]]
    ) -> Dict:
        """
        Send evaluation request to AI component.

        Args:
            question: Original question/prompt
            answer: AI-generated answer to evaluate
            source_documents: List of source document dicts

        Returns:
            Dict with evaluation metrics
        """
        request_id = str(uuid.uuid4())

        payload = {
            "request_id": request_id,
            "question": question,
            "answer": answer,
            "source_documents": [
                {
                    "filename": doc["filename"],
                    "content": doc["content"]
                }
                for doc in source_documents
            ],
            "request_type": "evaluation"
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                logger.info(f"Sending evaluation request {request_id} to AI component")
                response = await client.post(
                    f"{self.ai_service_url}/evaluate",
                    json=payload
                )
                response.raise_for_status()

                result = response.json()
                logger.info(f"Evaluation completed for request {request_id}")
                return result

        except httpx.TimeoutException:
            logger.error(f"Evaluation timeout for request {request_id}")
            raise Exception("AI evaluation timed out")
        except httpx.HTTPError as e:
            logger.error(f"AI evaluation failed: {str(e)}")
            raise Exception(f"AI evaluation failed: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error in evaluation: {str(e)}")
            raise Exception(f"Evaluation error: {str(e)}")

    async def health_check(self) -> bool:
        """
        Check if AI component service is healthy.

        Returns:
            True if healthy, False otherwise
        """
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.ai_service_url}/health")
                return response.status_code == 200
        except Exception as e:
            logger.error(f"AI component health check failed: {str(e)}")
            return False
