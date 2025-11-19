"""
File processing API router.
Handles file uploads and AI processing.
"""
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import List
import logging
import time
import os
import uuid

from ..models.schemas import ProcessResponse
from ..services.template_storage import TemplateStorage
from ..services.ai_client import AIClient

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/process", tags=["processing"])

# Initialize services
template_storage = TemplateStorage()
ai_client = AIClient()

# Get PDF storage directory
PDF_STORAGE_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "storage",
    "pdfs"
)
os.makedirs(PDF_STORAGE_DIR, exist_ok=True)


@router.post("", response_model=ProcessResponse)
async def process_files(
    template_id: str = Form(...),
    files: List[UploadFile] = File(...)
):
    """
    Process uploaded PDF files with a template.

    Args:
        template_id: ID of the template to use
        files: List of uploaded PDF files

    Returns:
        Processing results with AI answer and metrics
    """
    start_time = time.time()
    request_id = str(uuid.uuid4())

    try:
        # Validate template exists
        template = template_storage.get_template(template_id)
        if template is None:
            raise HTTPException(status_code=404, detail="Template not found")

        logger.info(f"Processing {len(files)} file(s) with template: {template['name']}")

        # Save PDFs and prepare file references for AI component
        pdf_file_refs = []
        pdf_file_paths = []  # Track for cleanup

        for uploaded_file in files:
            # Validate file type
            if not uploaded_file.filename.lower().endswith('.pdf'):
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid file type: {uploaded_file.filename}. Only PDF files are supported."
                )

            # Read file content
            pdf_bytes = await uploaded_file.read()

            # Save PDF file
            pdf_filename = f"{request_id}_{uploaded_file.filename}"
            pdf_path = os.path.join(PDF_STORAGE_DIR, pdf_filename)

            with open(pdf_path, 'wb') as f:
                f.write(pdf_bytes)

            logger.info(f"Saved PDF {uploaded_file.filename} to: {pdf_path}")
            pdf_file_paths.append(pdf_path)

            # Store file reference (path to PDF)
            pdf_file_refs.append({
                "filename": uploaded_file.filename,
                "file_path": pdf_path
            })

        # Send to AI component for analysis
        # AI component will handle PDF extraction
        try:
            analysis_result = await ai_client.analyze(
                element_name=template["name"],
                file_type=template["file_type"],
                prompt=template["prompt"],
                file_references=pdf_file_refs,
                formatting_instructions=template.get("formatting_instructions")
            )

            ai_answer = analysis_result.get("answer", "")
            metrics = analysis_result.get("metrics")  # AI component returns both answer and metrics
            logger.info(f"AI analysis completed for request {request_id}")

        except Exception as e:
            logger.error(f"AI analysis failed: {str(e)}")
            # Clean up PDF files on error
            for path in pdf_file_paths:
                if os.path.exists(path):
                    try:
                        os.remove(path)
                    except Exception:
                        pass
            raise HTTPException(
                status_code=500,
                detail=f"AI analysis failed: {str(e)}"
            )

        # Clean up PDF files after processing
        for path in pdf_file_paths:
            if os.path.exists(path):
                try:
                    os.remove(path)
                except Exception as e:
                    logger.warning(f"Failed to delete PDF {path}: {str(e)}")

        processing_time = time.time() - start_time

        return ProcessResponse(
            request_id=request_id,
            template_name=template["name"],
            answer=ai_answer,
            metrics=metrics,
            processing_time=processing_time
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Processing error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Processing failed: {str(e)}"
        )


@router.get("/health")
async def health_check():
    """
    Check health of processing service and AI component.

    Returns:
        Health status
    """
    ai_healthy = await ai_client.health_check()

    return {
        "backend": "healthy",
        "ai_component": "healthy" if ai_healthy else "unhealthy"
    }
