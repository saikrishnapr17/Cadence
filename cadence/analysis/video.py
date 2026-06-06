from dataclasses import dataclass
from typing import List, Dict, Any, Optional
import cv2
import numpy as np
from scenedetect import detect, ContentDetector


@dataclass
class Scene:
    """Represents a video scene."""
    start_time: float
    end_time: float
    motion_energy: float
    brightness: float
    has_faces: bool


@dataclass
class VideoAnalysis:
    """Result of video scene and motion analysis."""
    scenes: List[Scene]


def detect_scenes(video_path: str, threshold: float = 27.0) -> List[tuple]:
    """
    Detect scene boundaries using PySceneDetect.
    
    Args:
        video_path: Path to video file
        threshold: ContentDetector threshold (27.0 is recommended)
        
    Returns:
        List of (start_time, end_time) tuples in seconds
    """
    try:
        scenes = detect(video_path, ContentDetector(threshold=threshold))
        return [(float(start.get_seconds()), float(end.get_seconds())) 
                for start, end in scenes]
    except Exception as e:
        print(f"Error detecting scenes: {e}")
        return []


def compute_motion_energy(frame1: np.ndarray, frame2: np.ndarray) -> float:
    """
    Compute motion energy between two consecutive frames.
    
    Args:
        frame1: First frame
        frame2: Second frame
        
    Returns:
        Motion energy as float (0.0 to 1.0)
    """
    try:
        # Convert to grayscale if needed
        if len(frame1.shape) == 3:
            gray1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY)
        else:
            gray1 = frame1
            
        if len(frame2.shape) == 3:
            gray2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY)
        else:
            gray2 = frame2
        
        # Compute frame difference
        diff = cv2.absdiff(gray1, gray2)
        energy = float(np.mean(diff)) / 255.0  # Normalize to 0-1
        return energy
    except Exception as e:
        print(f"Error computing motion energy: {e}")
        return 0.0


def compute_brightness(frame: np.ndarray) -> float:
    """
    Compute average brightness of a frame.
    
    Args:
        frame: Video frame
        
    Returns:
        Brightness as float (0.0 to 1.0)
    """
    try:
        if len(frame.shape) == 3:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        else:
            gray = frame
        
        brightness = float(np.mean(gray)) / 255.0
        return brightness
    except Exception as e:
        print(f"Error computing brightness: {e}")
        return 0.0


def detect_faces(frame: np.ndarray) -> bool:
    """
    Detect if frame contains faces using Haar Cascade.
    
    Args:
        frame: Video frame
        
    Returns:
        True if faces detected, False otherwise
    """
    try:
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        face_cascade = cv2.CascadeClassifier(cascade_path)
        
        if len(frame.shape) == 3:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        else:
            gray = frame
        
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        return len(faces) > 0
    except Exception as e:
        print(f"Error detecting faces: {e}")
        return False


def analyze_video(video_path: str) -> VideoAnalysis:
    """
    Analyze video for scenes, motion, brightness, and faces.
    
    Args:
        video_path: Path to video file
        
    Returns:
        VideoAnalysis dataclass with scene information
    """
    try:
        # Detect scene boundaries
        scene_boundaries = detect_scenes(video_path)
        
        if not scene_boundaries:
            print(f"No scenes detected in {video_path}")
            return VideoAnalysis(scenes=[])
        
        # Open video file
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            print(f"Failed to open video file: {video_path}")
            return VideoAnalysis(scenes=[])
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        scenes = []
        prev_frame = None
        frame_idx = 0
        
        while frame_idx < len(scene_boundaries):
            start_time, end_time = scene_boundaries[frame_idx]
            
            # Initialize metrics for this scene
            motion_energies = []
            brightnesses = []
            has_faces = False
            
            # Sample frames from the scene (every 5th frame to avoid processing all)
            start_frame = int(start_time * fps)
            end_frame = int(end_time * fps)
            
            cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
            
            frame_sample_interval = max(1, (end_frame - start_frame) // 10)  # Sample ~10 frames per scene
            sample_frame_idx = start_frame
            
            while sample_frame_idx <= end_frame:
                cap.set(cv2.CAP_PROP_POS_FRAMES, sample_frame_idx)
                ret, frame = cap.read()
                
                if not ret:
                    break
                
                # Compute brightness
                brightness = compute_brightness(frame)
                brightnesses.append(brightness)
                
                # Detect faces
                if detect_faces(frame):
                    has_faces = True
                
                # Compute motion energy
                if prev_frame is not None:
                    motion = compute_motion_energy(prev_frame, frame)
                    motion_energies.append(motion)
                
                prev_frame = frame
                sample_frame_idx += frame_sample_interval
            
            # Compute average metrics for scene
            avg_motion = np.mean(motion_energies) if motion_energies else 0.0
            avg_brightness = np.mean(brightnesses) if brightnesses else 0.5
            
            scenes.append(Scene(
                start_time=float(start_time),
                end_time=float(end_time),
                motion_energy=float(avg_motion),
                brightness=float(avg_brightness),
                has_faces=has_faces
            ))
            
            frame_idx += 1
        
        cap.release()
        return VideoAnalysis(scenes=scenes)
        
    except Exception as e:
        print(f"Error analyzing video: {e}")
        return VideoAnalysis(scenes=[])
