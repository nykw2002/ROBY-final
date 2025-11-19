"""
Data models for AI Component API requests and responses.
"""
from typing import List, Dict, Any, Optional, Literal
from pydantic import BaseModel, Field


class FileData(BaseModel):
    """Represents a file with its content and metadata."""
    filename: str
    content: str
    metadata: Optional[Dict[str, Any]] = None


class FileReference(BaseModel):
    """Represents a file by path (for analysis requests)."""
    filename: str
    file_path: str
    metadata: Optional[Dict[str, Any]] = None


class AnalysisRequest(BaseModel):
    """Request for AI analysis."""
    request_id: str
    element_name: str
    file_type: Literal["PPR-Rx", "PPR-Vx"]
    prompt: str
    formatting_instructions: Optional[str] = None
    files: List[FileReference]
    request_type: Literal["analysis"] = "analysis"


class EvaluationRequest(BaseModel):
    """Request for evaluation metrics."""
    request_id: str
    question: str
    answer: str
    source_documents: List[FileData]
    request_type: Literal["evaluation"] = "evaluation"


class MetricScore(BaseModel):
    """Individual metric score with justification."""
    score: float = Field(..., ge=0.0, le=1.0)
    justification: str


class EvaluationMetrics(BaseModel):
    """Complete evaluation metrics."""
    groundedness: MetricScore
    accuracy: MetricScore
    relevance: MetricScore
    overall_score: float = Field(..., ge=0.0, le=1.0)
    needs_review: bool


class AnalysisResponse(BaseModel):
    """Response from AI analysis."""
    request_id: str
    answer: str
    metrics: Optional[EvaluationMetrics] = None


class ErrorResponse(BaseModel):
    """Error response."""
    request_id: str
    error: str
    detail: Optional[str] = None
