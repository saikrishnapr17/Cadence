import json
import os
from typing import Any
import numpy as np
from groq import Groq
from cadence.analysis.beat import analyze_video_audio
from cadence.analysis.video import analyze_video
from cadence.rag.retriever import retrieve_context
from cadence.api.schemas import CutSuggestion
from cadence.agent.state import AgentState


def beat_analysis_node(state: AgentState) -> AgentState:
    """
    Analyze audio beats from video.
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with beat analysis
    """
    try:
        beat_analysis = analyze_video_audio(state["video_path"])
        state["beat_analysis"] = beat_analysis
        print(f"Beat analysis complete: {len(beat_analysis.beat_times)} beats detected, BPM: {beat_analysis.bpm}")
    except Exception as e:
        print(f"Error in beat_analysis_node: {e}")
        state["beat_analysis"] = None
    
    return state


def video_analysis_node(state: AgentState) -> AgentState:
    """
    Analyze video scenes, motion, brightness, and faces.
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with video analysis
    """
    try:
        video_analysis = analyze_video(state["video_path"])
        state["video_analysis"] = video_analysis
        print(f"Video analysis complete: {len(video_analysis.scenes)} scenes detected")
    except Exception as e:
        print(f"Error in video_analysis_node: {e}")
        state["video_analysis"] = None
    
    return state


def rag_retrieval_node(state: AgentState) -> AgentState:
    """
    Retrieve relevant editing context from RAG system.
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with RAG context
    """
    try:
        query = f"{state['genre']} {state['mood']} editing style"
        context = retrieve_context(query, k=5)
        state["rag_context"] = context
        print(f"Retrieved {len(context)} context documents")
    except Exception as e:
        print(f"Error in rag_retrieval_node: {e}")
        state["rag_context"] = []
    
    return state


def correlator_node(state: AgentState) -> AgentState:
    """
    Cross-correlate beat timestamps with scene boundaries and motion energy
    to produce cut candidates.
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with cut candidates
    """
    cut_candidates = []
    
    try:
        beat_analysis = state.get("beat_analysis")
        video_analysis = state.get("video_analysis")
        
        if not beat_analysis or not video_analysis:
            state["cut_candidates"] = cut_candidates
            return state
        
        # Collect all candidate timestamps from multiple signals
        candidates_with_scores = {}
        
        # 1. Add beat timestamps with high energy as candidates
        if beat_analysis.beat_times and beat_analysis.energy_per_beat:
            energy_threshold = np.percentile(beat_analysis.energy_per_beat, 60)  # Top 40%
            for beat_time, energy in zip(beat_analysis.beat_times, beat_analysis.energy_per_beat):
                if energy >= energy_threshold:
                    candidates_with_scores[beat_time] = candidates_with_scores.get(beat_time, 0) + energy
        
        # 2. Add scene boundaries as candidates
        if video_analysis.scenes:
            for scene in video_analysis.scenes:
                # Scene start
                candidates_with_scores[scene.start_time] = candidates_with_scores.get(scene.start_time, 0) + 0.5
                
                # Scene end (a cut point)
                candidates_with_scores[scene.end_time] = candidates_with_scores.get(scene.end_time, 0) + 0.5
        
        # 3. Add motion energy peaks as candidates
        if video_analysis.scenes:
            motion_energies = [scene.motion_energy for scene in video_analysis.scenes]
            motion_threshold = np.percentile(motion_energies, 60) if motion_energies else 0.5
            
            for scene in video_analysis.scenes:
                if scene.motion_energy >= motion_threshold:
                    # Add a candidate near the middle of high-motion scene
                    candidate_time = (scene.start_time + scene.end_time) / 2
                    candidates_with_scores[candidate_time] = candidates_with_scores.get(candidate_time, 0) + scene.motion_energy
        
        # Sort candidates by score and take top ones
        sorted_candidates = sorted(candidates_with_scores.items(), key=lambda x: x[1], reverse=True)
        cut_candidates = [float(time) for time, score in sorted_candidates[:20]]  # Top 20 candidates
        cut_candidates.sort()  # Sort chronologically
        
        state["cut_candidates"] = cut_candidates
        print(f"Generated {len(cut_candidates)} cut candidates")
        
    except Exception as e:
        print(f"Error in correlator_node: {e}")
        state["cut_candidates"] = []
    
    return state


def llm_node(state: AgentState) -> AgentState:
    """
    Call LLM to refine cut suggestions based on all analysis data.
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with cut suggestions
    """
    suggestions = []
    
    try:
        beat_analysis = state.get("beat_analysis")
        video_analysis = state.get("video_analysis")
        rag_context = state.get("rag_context", [])
        cut_candidates = state.get("cut_candidates", [])
        
        if not beat_analysis or not video_analysis or not cut_candidates:
            state["cut_suggestions"] = suggestions
            return state
        
        # Build prompt components
        high_energy_beats = [
            t for t, e in zip(beat_analysis.beat_times, beat_analysis.energy_per_beat)
            if e >= np.percentile(beat_analysis.energy_per_beat, 70)
        ] if beat_analysis.energy_per_beat else []
        
        scenes_summary = "\n".join([
            f"- Scene {i+1}: {s.start_time:.2f}s-{s.end_time:.2f}s | "
            f"Motion: {s.motion_energy:.2f} | Brightness: {s.brightness:.2f} | Faces: {s.has_faces}"
            for i, s in enumerate(video_analysis.scenes[:10])  # First 10 scenes
        ])
        
        context_text = "\n".join(rag_context[:3]) if rag_context else "No context available"
        
        candidates_text = ", ".join([f"{c:.2f}s" for c in cut_candidates[:10]])
        
        # Build system prompt
        system_prompt = """You are an expert video editor. Given beat analysis data, video scene data, and editing style context, suggest precise cut points.
Always respond in valid JSON matching this schema:
{"suggestions": [{"timestamp": float, "reason": string, "confidence": float}]}"""
        
        # Build user prompt
        user_prompt = f"""Genre: {state['genre']}
Mood: {state['mood']}

Beat analysis:
- BPM: {beat_analysis.bpm:.2f}
- Beat timestamps: {', '.join([f'{t:.2f}' for t in beat_analysis.beat_times[:10]])}
- High energy beats: {', '.join([f'{t:.2f}' for t in high_energy_beats[:5]])}

Video scenes:
{scenes_summary}

Editing style context:
{context_text}

Cut candidates from analysis: {candidates_text}

Suggest the best cut points from the candidates above. 
Prioritise cuts where beats align with scene changes or motion peaks.
Return JSON only."""
        
        # Call Groq API
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            print("Warning: GROQ_API_KEY not set")
            # Return candidates as fallback
            suggestions = [
                CutSuggestion(
                    timestamp=float(t),
                    reason="Automatic candidate from correlation analysis",
                    confidence=0.5
                )
                for t in cut_candidates[:5]
            ]
            state["cut_suggestions"] = suggestions
            return state
        
        client = Groq(api_key=api_key)
        
        message = client.messages.create(
            model="llama-3.3-70b",
            max_tokens=1024,
            system=system_prompt,
            messages=[
                {"role": "user", "content": user_prompt}
            ]
        )
        
        response_text = message.content[0].text
        
        # Parse JSON response
        try:
            response_json = json.loads(response_text)
            suggestions_data = response_json.get("suggestions", [])
            
            for suggestion in suggestions_data:
                suggestions.append(CutSuggestion(
                    timestamp=float(suggestion.get("timestamp", 0)),
                    reason=suggestion.get("reason", ""),
                    confidence=float(suggestion.get("confidence", 0.5))
                ))
        except json.JSONDecodeError:
            print(f"Failed to parse LLM response as JSON: {response_text}")
            # Fallback to candidates
            suggestions = [
                CutSuggestion(
                    timestamp=float(t),
                    reason="Fallback from correlation analysis",
                    confidence=0.5
                )
                for t in cut_candidates[:5]
            ]
        
        state["cut_suggestions"] = suggestions
        print(f"Generated {len(suggestions)} cut suggestions from LLM")
        
    except Exception as e:
        print(f"Error in llm_node: {e}")
        # Fallback: return cut candidates as suggestions
        state["cut_suggestions"] = [
            CutSuggestion(
                timestamp=float(t),
                reason="Error in LLM processing, using correlation analysis",
                confidence=0.3
            )
            for t in state.get("cut_candidates", [])[:5]
        ]
    
    return state
