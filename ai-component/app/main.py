"""
AI Component FastAPI Service
Provides endpoints for AI analysis and evaluation.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
import logging
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from .models.schemas import (
    AnalysisRequest,
    EvaluationRequest,
    AnalysisResponse,
    ErrorResponse
)
from .services.analyzer import AIAnalyzer
from .services.evaluator import AIEvaluator
from .services.content_manager import prepare_files_for_analysis
from .services.file_loader import FileLoader
from .services.pdf_extractor import PDFExtractor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Component Service",
    description="AI-powered file analysis and evaluation service",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Check Kong Gateway credentials
kgw_client_id = os.getenv('KGW_CLIENT_ID')
kgw_client_secret = os.getenv('KGW_CLIENT_SECRET')
if not kgw_client_id or not kgw_client_secret:
    logger.warning("Kong Gateway credentials (KGW_CLIENT_ID, KGW_CLIENT_SECRET) not set in environment variables")


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "service": "AI Component",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    """Detailed health check."""
    return {
        "status": "healthy",
        "kong_gateway_configured": bool(kgw_client_id and kgw_client_secret)
    }


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze(request: AnalysisRequest):
    """
    Analyze PDF files based on user prompt.

    Full processing flow:
    1. Load PDFs from file paths
    2. Extract text from PDFs (pdfplumber/OCR)
    3. Run AI analysis with tools
    4. Run evaluation to get metrics
    5. Return answer and metrics

    Args:
        request: AnalysisRequest with PDF file paths and prompt

    Returns:
        AnalysisResponse with AI-generated answer and metrics
    """
    try:
        logger.info(f"Analysis request received: {request.request_id}")
        logger.info(f"PDF files to process: {len(request.files)}")

        # Initialize services
        analyzer = AIAnalyzer()
        evaluator = AIEvaluator()
        file_loader = FileLoader()
        pdf_extractor = PDFExtractor()

        # Step 1: Load PDF files from paths
        file_references = [
            {
                "filename": file_ref.filename,
                "file_path": file_ref.file_path,
                "metadata": file_ref.metadata or {}
            }
            for file_ref in request.files
        ]

        logger.info("Loading PDF files from paths...")
        pdfs_bytes_dict = file_loader.load_multiple_pdf_files(file_references)

        # Step 2: Extract text from PDFs
        logger.info("Extracting text from PDFs...")
        extracted_files = []
        for filename, pdf_bytes in pdfs_bytes_dict.items():
            try:
                text, metadata = pdf_extractor.extract_text(pdf_bytes, filename)
                logger.info(f"Extracted text from {filename}: {len(text)} chars")

                # Merge metadata from file reference
                file_ref_metadata = next(
                    (fr["metadata"] for fr in file_references if fr["filename"] == filename),
                    {}
                )
                metadata.update(file_ref_metadata)

                extracted_files.append({
                    "filename": filename,
                    "content": text,
                    "metadata": metadata
                })
            except Exception as e:
                logger.error(f"Failed to extract text from {filename}: {str(e)}")
                raise Exception(f"Text extraction failed for {filename}: {str(e)}")

        logger.info(f"Extracted text from {len(extracted_files)} file(s), Total content length: {sum(len(f['content']) for f in extracted_files)} chars")

        # Prepare files (checks size, logs warnings, but doesn't truncate)
        prepared_files = prepare_files_for_analysis(extracted_files)

        # Step 3: Perform AI analysis
        logger.info(f"Starting AI analysis...")
        answer = analyzer.analyze(
            prompt=request.prompt,
            files=prepared_files,
            element_name=request.element_name,
            file_type=request.file_type,
            formatting_instructions=request.formatting_instructions
        )

        logger.info(f"Analysis completed: {request.request_id}")

        # Step 4: Run evaluation to get metrics
        logger.info(f"Starting evaluation...")
        try:
            metrics = evaluator.evaluate(
                question=request.prompt,
                answer=answer,
                source_documents=extracted_files
            )
            logger.info(f"Evaluation completed: {request.request_id}")
        except Exception as e:
            logger.error(f"Evaluation failed: {str(e)}")
            # Continue without metrics rather than failing
            metrics = None

        # Step 5: Return both answer and metrics
        return AnalysisResponse(
            request_id=request.request_id,
            answer=answer,
            metrics=metrics
        )

    except FileNotFoundError as e:
        logger.error(f"PDF file not found: {str(e)}")
        raise HTTPException(
            status_code=404,
            detail=f"PDF file not found: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Analysis failed with exception: {type(e).__name__}")
        logger.error(f"Error message: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )


@app.post("/evaluate", response_model=AnalysisResponse)
async def evaluate(request: EvaluationRequest):
    """
    Evaluate an AI answer for Groundedness, Accuracy, and Relevance.

    Args:
        request: EvaluationRequest with question, answer, and source documents

    Returns:
        AnalysisResponse with evaluation metrics
    """
    try:
        logger.info(f"Evaluation request received: {request.request_id}")
        logger.info(f"Answer length: {len(request.answer)} chars, Documents: {len(request.source_documents)}")

        # Initialize evaluator
        evaluator = AIEvaluator()

        # Convert source documents to dict format
        source_documents = [
            {
                "filename": doc.filename,
                "content": doc.content
            }
            for doc in request.source_documents
        ]

        # Perform evaluation
        logger.info(f"Starting evaluation...")
        metrics = evaluator.evaluate(
            question=request.question,
            answer=request.answer,
            source_documents=source_documents
        )

        logger.info(f"Evaluation completed: {request.request_id}")

        return AnalysisResponse(
            request_id=request.request_id,
            answer=request.answer,
            metrics=metrics
        )

    except Exception as e:
        logger.error(f"Evaluation failed with exception: {type(e).__name__}")
        logger.error(f"Error message: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Evaluation failed: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
