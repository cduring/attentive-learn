"""
Eye Detection Module

This module handles real-time eye detection using MediaPipe and OpenCV.
It provides functions to detect eyes in webcam frames and determine
when eyes are on-screen or off-screen.
"""

import cv2
import mediapipe as mp
import numpy as np
from typing import Tuple, Optional, List
import time

class EyeDetector:
    """
    A class for detecting eyes in real-time video frames using MediaPipe.
    """
    
    def __init__(self, confidence_threshold: float = 0.5):
        """
        Initialize the eye detector.
        
        Args:
            confidence_threshold: Minimum confidence for face detection
        """
        self.confidence_threshold = confidence_threshold
        
        # Initialize MediaPipe Face Mesh
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Face mesh configuration
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=confidence_threshold,
            min_tracking_confidence=confidence_threshold
        )
        
        # Eye landmark indices (MediaPipe face mesh)
        # Left eye landmarks
        self.LEFT_EYE_LANDMARKS = [
            362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398
        ]
        
        # Right eye landmarks
        self.RIGHT_EYE_LANDMARKS = [
            33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246
        ]
        
        # Eye region bounding box padding
        self.EYE_PADDING = 10
        
        # Off-screen detection threshold (consecutive frames without eyes)
        self.OFF_SCREEN_THRESHOLD = 5
        self.frames_without_eyes = 0
        
    def detect_eyes(self, frame: np.ndarray) -> Tuple[bool, Optional[List], float]:
        """
        Detect eyes in the given frame.
        
        Args:
            frame: Input video frame (BGR format)
            
        Returns:
            Tuple of (eyes_detected, eye_landmarks, confidence_score)
        """
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame
        results = self.face_mesh.process(rgb_frame)
        
        if results.multi_face_landmarks:
            # Get the first face detected
            face_landmarks = results.multi_face_landmarks[0]
            
            # Extract eye landmarks
            left_eye_landmarks = []
            right_eye_landmarks = []
            
            h, w, _ = frame.shape
            
            # Get left eye landmarks
            for landmark_id in self.LEFT_EYE_LANDMARKS:
                landmark = face_landmarks.landmark[landmark_id]
                x = int(landmark.x * w)
                y = int(landmark.y * h)
                left_eye_landmarks.append((x, y))
            
            # Get right eye landmarks
            for landmark_id in self.RIGHT_EYE_LANDMARKS:
                landmark = face_landmarks.landmark[landmark_id]
                x = int(landmark.x * w)
                y = int(landmark.y * h)
                right_eye_landmarks.append((x, y))
            
            # Calculate confidence based on landmark visibility
            confidence = self._calculate_confidence(face_landmarks)
            
            # Check if eyes are within frame bounds
            eyes_in_frame = self._check_eyes_in_frame(left_eye_landmarks, right_eye_landmarks, w, h)
            
            if eyes_in_frame:
                self.frames_without_eyes = 0
                return True, [left_eye_landmarks, right_eye_landmarks], confidence
            else:
                self.frames_without_eyes += 1
                return False, None, confidence
        else:
            self.frames_without_eyes += 1
            return False, None, 0.0
    
    def _calculate_confidence(self, face_landmarks) -> float:
        """
        Calculate confidence score based on landmark visibility.
        
        Args:
            face_landmarks: MediaPipe face landmarks
            
        Returns:
            Confidence score between 0 and 1
        """
        # Count visible landmarks (z > 0 means visible)
        visible_landmarks = sum(1 for landmark in face_landmarks.landmark if landmark.z > 0)
        total_landmarks = len(face_landmarks.landmark)
        
        return visible_landmarks / total_landmarks if total_landmarks > 0 else 0.0
    
    def _check_eyes_in_frame(self, left_eye: List[Tuple], right_eye: List[Tuple], 
                            frame_width: int, frame_height: int) -> bool:
        """
        Check if detected eyes are within the frame bounds.
        
        Args:
            left_eye: Left eye landmark coordinates
            right_eye: Right eye landmark coordinates
            frame_width: Width of the frame
            frame_height: Height of the frame
            
        Returns:
            True if eyes are in frame, False otherwise
        """
        if not left_eye or not right_eye:
            return False
        
        # Check if any eye landmarks are outside frame bounds
        for eye_landmarks in [left_eye, right_eye]:
            for x, y in eye_landmarks:
                if x < 0 or x >= frame_width or y < 0 or y >= frame_height:
                    return False
        
        return True
    
    def is_eyes_off_screen(self) -> bool:
        """
        Determine if eyes have been off-screen for enough consecutive frames.
        
        Returns:
            True if eyes are considered off-screen
        """
        return self.frames_without_eyes >= self.OFF_SCREEN_THRESHOLD
    
    def get_off_screen_duration(self, start_time: float) -> float:
        """
        Calculate how long eyes have been off-screen.
        
        Args:
            start_time: Timestamp when eyes first went off-screen
            
        Returns:
            Duration in seconds
        """
        if self.is_eyes_off_screen():
            return time.time() - start_time
        return 0.0
    
    def draw_eye_regions(self, frame: np.ndarray, eye_landmarks: List) -> np.ndarray:
        """
        Draw eye regions and landmarks on the frame.
        
        Args:
            frame: Input video frame
            eye_landmarks: List of eye landmark coordinates
            
        Returns:
            Frame with eye regions drawn
        """
        if not eye_landmarks:
            return frame
        
        frame_copy = frame.copy()
        
        # Draw left eye
        if eye_landmarks[0]:
            left_eye_points = np.array(eye_landmarks[0], dtype=np.int32)
            cv2.polylines(frame_copy, [left_eye_points], True, (0, 255, 0), 2)
            
            # Draw individual landmarks
            for point in eye_landmarks[0]:
                cv2.circle(frame_copy, point, 2, (0, 0, 255), -1)
        
        # Draw right eye
        if eye_landmarks[1]:
            right_eye_points = np.array(eye_landmarks[1], dtype=np.int32)
            cv2.polylines(frame_copy, [right_eye_points], True, (0, 255, 0), 2)
            
            # Draw individual landmarks
            for point in eye_landmarks[1]:
                cv2.circle(frame_copy, point, 2, (0, 0, 255), -1)
        
        return frame_copy
    
    def release(self):
        """Release resources."""
        if hasattr(self, 'face_mesh'):
            self.face_mesh.close() 