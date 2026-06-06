"""
Example script demonstrating how to use Cadence programmatically.
This can be used for testing or integration with other systems.
"""

import os
import json
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import Cadence modules
from cadence.agent.graph import run_agent
from cadence.rag.ingest import ingest_docs
from cadence.analysis.beat import analyze_video_audio
from cadence.analysis.video import analyze_video


def example_1_ingest_documents():
    """
    Example 1: Ingest documents into ChromaDB
    """
    print("\n" + "="*60)
    print("Example 1: Ingesting Documents")
    print("="*60)
    
    docs_dir = "./cadence/docs"
    doc_count = ingest_docs(docs_dir=docs_dir)
    print(f"✓ Ingested {doc_count} document chunks into ChromaDB")


def example_2_analyze_beat(video_path: str = "./sample_video.mp4"):
    """
    Example 2: Analyze beats from a video
    """
    print("\n" + "="*60)
    print("Example 2: Beat Analysis")
    print("="*60)
    
    if not Path(video_path).exists():
        print(f"⚠ Video file not found: {video_path}")
        print("  Skipping this example")
        return
    
    beat_analysis = analyze_video_audio(video_path)
    
    print(f"✓ Beat Analysis Complete:")
    print(f"  - BPM: {beat_analysis.bpm:.2f}")
    print(f"  - Total Beats: {len(beat_analysis.beat_times)}")
    print(f"  - Total Onsets: {len(beat_analysis.onset_times)}")
    print(f"  - Avg Energy: {sum(beat_analysis.energy_per_beat) / len(beat_analysis.energy_per_beat) if beat_analysis.energy_per_beat else 0:.2f}")
    
    if beat_analysis.beat_times:
        print(f"  - First 5 beats: {[f'{t:.2f}s' for t in beat_analysis.beat_times[:5]]}")


def example_3_analyze_video(video_path: str = "./sample_video.mp4"):
    """
    Example 3: Analyze video scenes
    """
    print("\n" + "="*60)
    print("Example 3: Video Analysis")
    print("="*60)
    
    if not Path(video_path).exists():
        print(f"⚠ Video file not found: {video_path}")
        print("  Skipping this example")
        return
    
    video_analysis = analyze_video(video_path)
    
    print(f"✓ Video Analysis Complete:")
    print(f"  - Total Scenes: {len(video_analysis.scenes)}")
    
    if video_analysis.scenes:
        print(f"  - First 3 scenes:")
        for i, scene in enumerate(video_analysis.scenes[:3]):
            print(f"    Scene {i+1}: {scene.start_time:.2f}s - {scene.end_time:.2f}s")
            print(f"      Motion: {scene.motion_energy:.2f} | Brightness: {scene.brightness:.2f} | Faces: {scene.has_faces}")


def example_4_full_pipeline(video_path: str = "./sample_video.mp4"):
    """
    Example 4: Run the complete agent pipeline
    """
    print("\n" + "="*60)
    print("Example 4: Full Agent Pipeline")
    print("="*60)
    
    if not Path(video_path).exists():
        print(f"⚠ Video file not found: {video_path}")
        print("  Please provide a valid video file path")
        print("  Skipping this example")
        return
    
    print(f"Processing video: {video_path}")
    print("Running agent pipeline...")
    
    # Run the agent
    final_state = run_agent(
        video_path=video_path,
        genre="action",
        mood="energetic"
    )
    
    # Extract results
    beat_analysis = final_state.get("beat_analysis")
    video_analysis = final_state.get("video_analysis")
    cut_candidates = final_state.get("cut_candidates", [])
    cut_suggestions = final_state.get("cut_suggestions", [])
    
    print("\n✓ Pipeline Results:")
    print(f"  - BPM: {beat_analysis.bpm:.2f}" if beat_analysis else "  - BPM: N/A")
    print(f"  - Beats Detected: {len(beat_analysis.beat_times) if beat_analysis else 0}")
    print(f"  - Scenes Detected: {len(video_analysis.scenes) if video_analysis else 0}")
    print(f"  - Cut Candidates: {len(cut_candidates)}")
    print(f"  - Final Suggestions: {len(cut_suggestions)}")
    
    if cut_suggestions:
        print(f"\n  Top suggestions:")
        for i, suggestion in enumerate(cut_suggestions[:5]):
            print(f"    {i+1}. {suggestion.timestamp:.2f}s - {suggestion.reason}")
            print(f"       Confidence: {suggestion.confidence:.2%}")


def example_5_programmatic_request():
    """
    Example 5: Make programmatic requests (as if from API)
    """
    print("\n" + "="*60)
    print("Example 5: Programmatic API Usage")
    print("="*60)
    
    from cadence.api.schemas import CutRequest, CutResponse
    
    # Create a request
    request = CutRequest(
        video_path="./sample_video.mp4",
        genre="cinematic",
        mood="dramatic"
    )
    
    print(f"✓ Created CutRequest:")
    print(f"  - Video: {request.video_path}")
    print(f"  - Genre: {request.genre}")
    print(f"  - Mood: {request.mood}")
    
    # In a real scenario, this would be sent to the API
    print(f"\n  This request would be sent to: POST /cut")


def example_6_compare_genres(video_path: str = "./sample_video.mp4"):
    """
    Example 6: Compare suggestions for different genres
    """
    print("\n" + "="*60)
    print("Example 6: Genre Comparison")
    print("="*60)
    
    if not Path(video_path).exists():
        print(f"⚠ Video file not found: {video_path}")
        print("  Skipping this example")
        return
    
    genres = ["action", "cinematic", "vlog"]
    
    print(f"Comparing cut suggestions across genres for: {video_path}")
    
    for genre in genres:
        print(f"\n  Processing as '{genre}' content...")
        final_state = run_agent(
            video_path=video_path,
            genre=genre,
            mood="energetic"
        )
        
        suggestions = final_state.get("cut_suggestions", [])
        print(f"    Found {len(suggestions)} suggestions")
        
        if suggestions:
            avg_confidence = sum(s.confidence for s in suggestions) / len(suggestions)
            print(f"    Average confidence: {avg_confidence:.2%}")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("Cadence - AI-Powered Video Editor")
    print("Example Usage Guide")
    print("="*60)
    
    # Run examples
    print("\nNote: Some examples require a video file to process.")
    print("To run all examples, place a video file at './sample_video.mp4'")
    
    # Always run ingestion first
    example_1_ingest_documents()
    
    # Run other examples (they'll skip gracefully if no video)
    video_file = "./sample_video.mp4"
    
    example_2_analyze_beat(video_file)
    example_3_analyze_video(video_file)
    example_4_full_pipeline(video_file)
    example_5_programmatic_request()
    example_6_compare_genres(video_file)
    
    print("\n" + "="*60)
    print("Examples Complete!")
    print("="*60)
    print("\nTo start the API server, run:")
    print("  python main.py")
    print("\nThen visit: http://localhost:8000/docs")
