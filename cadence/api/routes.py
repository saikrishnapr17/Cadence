from fastapi import APIRouter, HTTPException
from cadence.api.schemas import (
    IngestRequest,
    IngestResponse,
    CutRequest,
    CutResponse,
    HealthResponse
)
from cadence.rag.ingest import ingest_docs
from cadence.agent.graph import run_agent

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint.
    
    Returns:
        Health status
    """
    return HealthResponse(status="healthy")


@router.post("/ingest", response_model=IngestResponse)
async def ingest_endpoint(request: IngestRequest):
    """
    Ingest documents into the RAG system.
    
    Args:
        request: Ingest request with docs directory
        
    Returns:
        Ingest response with status and document count
    """
    try:
        doc_count = ingest_docs(docs_dir=request.docs_dir)
        return IngestResponse(
            status="success",
            doc_count=doc_count
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/cut", response_model=CutResponse)
async def cut_endpoint(request: CutRequest):
    """
    Generate cut suggestions for a video.
    
    Args:
        request: Cut request with video path, genre, and mood
        
    Returns:
        Cut suggestions
    """
    try:
        # Run the agent
        final_state = run_agent(
            video_path=request.video_path,
            genre=request.genre,
            mood=request.mood
        )
        
        # Extract suggestions from state
        suggestions = final_state.get("cut_suggestions", [])
        
        return CutResponse(suggestions=suggestions)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Video file not found: {request.video_path}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
