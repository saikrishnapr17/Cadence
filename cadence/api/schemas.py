from pydantic import BaseModel, Field
from typing import List


class CutSuggestion(BaseModel):
    """Represents a suggested cut point in a video."""
    timestamp: float = Field(..., description="Timestamp in seconds")
    reason: str = Field(..., description="Reason why this cut is suggested")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score 0.0 to 1.0")


class IngestRequest(BaseModel):
    """Request to ingest documents into the RAG system."""
    docs_dir: str = Field(default="./cadence/docs", description="Directory containing documents to ingest")


class CutRequest(BaseModel):
    """Request for cut suggestions."""
    video_path: str = Field(..., description="Path to video file")
    genre: str = Field(..., description="Genre of content (e.g., 'action', 'cinematic', 'vlog')")
    mood: str = Field(..., description="Mood of content (e.g., 'energetic', 'calm', 'dramatic')")


class CutResponse(BaseModel):
    """Response with cut suggestions."""
    suggestions: List[CutSuggestion] = Field(..., description="List of suggested cut points")


class IngestResponse(BaseModel):
    """Response from document ingestion."""
    status: str = Field(..., description="Status of ingestion")
    doc_count: int = Field(..., description="Number of documents ingested")


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(..., description="Health status")
