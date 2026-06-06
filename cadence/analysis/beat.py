import subprocess
import tempfile
import os
from dataclasses import dataclass
from typing import List, Optional
import librosa
import numpy as np


@dataclass
class BeatAnalysis:
    """Result of beat and onset analysis."""
    bpm: float
    beat_times: List[float]
    onset_times: List[float]
    energy_per_beat: List[float]


def extract_audio_with_ffmpeg(video_path: str, sample_rate: int = 22050) -> Optional[str]:
    """
    Extract audio from video file using FFmpeg via subprocess.
    
    Args:
        video_path: Path to video file
        sample_rate: Target sample rate for extracted audio
        
    Returns:
        Path to extracted mono WAV file, or None if extraction fails
    """
    try:
        # Create temporary file for output
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            temp_audio_path = tmp.name
        
        # Use subprocess to run FFmpeg
        cmd = [
            "ffmpeg",
            "-i", video_path,
            "-ac", "1",  # mono
            "-ar", str(sample_rate),  # sample rate
            "-loglevel", "error",  # suppress output
            temp_audio_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode != 0:
            print(f"FFmpeg error: {result.stderr}")
            if os.path.exists(temp_audio_path):
                os.remove(temp_audio_path)
            return None
        
        return temp_audio_path
    except Exception as e:
        print(f"Error extracting audio: {e}")
        return None


def analyze_beats(audio_path: str, sr: int = 22050) -> BeatAnalysis:
    """
    Analyze audio to detect beats, onsets, and energy.
    
    Args:
        audio_path: Path to audio file
        sr: Sample rate
        
    Returns:
        BeatAnalysis dataclass with beat and onset information
    """
    try:
        # Load audio
        y, sr = librosa.load(audio_path, sr=sr)
        
        # Estimate BPM
        onset_env = librosa.onset.onset_strength(y=y, sr=sr)
        bpm = librosa.feature.tempo(onset_envelope=onset_env, sr=sr)[0]
        
        # Detect beats
        beats = librosa.util.peak_pick(onset_env, pre_max=3, post_max=3, pre_avg=3, post_avg=3)
        beat_times = librosa.frames_to_time(beats, sr=sr).tolist()
        
        # Detect onsets (transients)
        onsets = librosa.onset.onset_detect(y=y, sr=sr, units='time')
        onset_times = onsets.tolist()
        
        # Compute energy per beat
        S = librosa.feature.melspectrogram(y=y, sr=sr)
        energy = np.sqrt(np.sum(S**2, axis=0))
        
        # Get energy at beat locations
        beat_frames = librosa.time_to_frames(beat_times, sr=sr)
        energy_per_beat = []
        for frame in beat_frames:
            if 0 <= frame < len(energy):
                energy_per_beat.append(float(energy[frame]))
            else:
                energy_per_beat.append(0.0)
        
        return BeatAnalysis(
            bpm=float(bpm),
            beat_times=beat_times,
            onset_times=onset_times,
            energy_per_beat=energy_per_beat
        )
    except Exception as e:
        print(f"Error analyzing beats: {e}")
        return BeatAnalysis(
            bpm=0.0,
            beat_times=[],
            onset_times=[],
            energy_per_beat=[]
        )


def analyze_video_audio(video_path: str) -> BeatAnalysis:
    """
    Extract audio from video and analyze beats.
    
    Args:
        video_path: Path to video file
        
    Returns:
        BeatAnalysis dataclass with beat information
    """
    audio_path = extract_audio_with_ffmpeg(video_path)
    
    if audio_path is None:
        print(f"Failed to extract audio from {video_path}")
        return BeatAnalysis(
            bpm=0.0,
            beat_times=[],
            onset_times=[],
            energy_per_beat=[]
        )
    
    try:
        analysis = analyze_beats(audio_path)
        return analysis
    finally:
        # Clean up temporary audio file
        if os.path.exists(audio_path):
            os.remove(audio_path)
