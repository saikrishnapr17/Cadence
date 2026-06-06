from langgraph.graph import StateGraph, START, END
from cadence.agent.state import AgentState
from cadence.agent.nodes import (
    beat_analysis_node,
    video_analysis_node,
    rag_retrieval_node,
    correlator_node,
    llm_node
)


def create_agent_graph():
    """
    Create and return the LangGraph state graph for video cut analysis.
    
    Graph structure:
    - START -> beat_analysis_node (parallel with video_analysis_node)
    - START -> video_analysis_node (parallel with beat_analysis_node)
    - Both join and go to rag_retrieval_node
    - rag_retrieval_node -> correlator_node
    - correlator_node -> llm_node
    - llm_node -> END
    
    Returns:
        Compiled LangGraph graph
    """
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("beat_analysis", beat_analysis_node)
    graph.add_node("video_analysis", video_analysis_node)
    graph.add_node("rag_retrieval", rag_retrieval_node)
    graph.add_node("correlator", correlator_node)
    graph.add_node("llm", llm_node)
    
    # Add edges
    # Parallel execution of beat and video analysis
    graph.add_edge(START, "beat_analysis")
    graph.add_edge(START, "video_analysis")
    
    # Both converge to RAG retrieval
    graph.add_edge("beat_analysis", "rag_retrieval")
    graph.add_edge("video_analysis", "rag_retrieval")
    
    # Sequential execution of remaining nodes
    graph.add_edge("rag_retrieval", "correlator")
    graph.add_edge("correlator", "llm")
    graph.add_edge("llm", END)
    
    # Compile the graph
    return graph.compile()


def run_agent(
    video_path: str,
    genre: str,
    mood: str,
    audio_path: str = None
) -> dict:
    """
    Run the full agent pipeline.
    
    Args:
        video_path: Path to video file
        genre: Genre of content
        mood: Mood of content
        audio_path: Optional pre-extracted audio path
        
    Returns:
        Final agent state with cut suggestions
    """
    # Create initial state
    initial_state: AgentState = {
        "video_path": video_path,
        "audio_path": audio_path,
        "genre": genre,
        "mood": mood,
        "beat_analysis": None,
        "video_analysis": None,
        "rag_context": [],
        "cut_candidates": [],
        "cut_suggestions": []
    }
    
    # Get compiled graph
    graph = create_agent_graph()
    
    # Run the graph
    final_state = graph.invoke(initial_state)
    
    return final_state
