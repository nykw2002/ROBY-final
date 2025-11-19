"""
Data models for Backend API.
"""
from typing import List, Dict, Any, Optional, Literal
from pydantic import BaseModel, Field
from datetime import datetime


class TemplateCreate(BaseModel):
    """Template creation request."""
    name: str
    file_type: Literal["PPR-Rx", "PPR-Vx"]
    prompt: str
    formatting_instructions: Optional[str] = None


class Template(BaseModel):
    """Template with ID and metadata."""
    id: str
    name: str
    file_type: Literal["PPR-Rx", "PPR-Vx"]
    prompt: str
    formatting_instructions: Optional[str] = None
    created_at: str
    updated_at: str


class ProcessRequest(BaseModel):
    """Request to process files with a template."""
    template_id: str


class MetricScore(BaseModel):
    """Individual metric score."""
    score: float
    justification: str


class EvaluationMetrics(BaseModel):
    """Evaluation metrics from AI."""
    groundedness: MetricScore
    accuracy: MetricScore
    relevance: MetricScore
    overall_score: float
    needs_review: bool


class ProcessResponse(BaseModel):
    """Response from file processing."""
    request_id: str
    template_name: str
    answer: str
    metrics: Optional[EvaluationMetrics] = None
    processing_time: Optional[float] = None


class ErrorResponse(BaseModel):
    """Error response."""
    error: str
    detail: Optional[str] = None
