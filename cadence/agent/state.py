from typing import TypedDict, List, Optional
from cadence.analysis.beat import BeatAnalysis
from cadence.analysis.video import VideoAnalysis
from cadence.api.schemas import CutSuggestion


class AgentState(TypedDict):
    """Shared state for the LangGraph agent."""
    video_path: str
    audio_path: Optional[str]
    genre: str
    mood: str
    beat_analysis: Optional[BeatAnalysis]
    video_analysis: Optional[VideoAnalysis]
    rag_context: List[str]
    cut_candidates: List[float]
    cut_suggestions: List[CutSuggestion]
