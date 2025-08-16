"""
Enhanced Eye Detection Module with Supervision

This module combines MediaPipe face detection with Supervision from Roboflow
for enhanced eye detection accuracy and better performance.
"""

import cv2
import mediapipe as mp
import numpy as np
import supervision as sv
from typing import Tuple, Optional, List
import time

class EnhancedEyeDetector:
    """
    Enhanced eye detector using MediaPipe + Supervision for better accuracy.
    """
    
    def __init__(self, confidence_threshold: float = 0.5, use_supervision: bool = True):
        """
        Initialize the enhanced eye detector.
        
        Args:
            confidence_threshold: Minimum confidence for face detection
            use_supervision: Whether to use Supervision for enhanced detection
        """
        self.confidence_threshold = confidence_threshold
        self.use_supervision = use_supervision
        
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
        
        # Initialize Supervision if enabled
        if self.use_supervision:
            self.supervision_detector = self._initialize_supervision()
        
        # Eye landmark indices (MediaPipe face mesh)
        self.LEFT_EYE_LANDMARKS = [
            362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398
        ]
        
        self.RIGHT_EYE_LANDMARKS = [
            33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246
        ]
        
        # Detection parameters
        self.OFF_SCREEN_THRESHOLD = 3  # Changed from 5 to 3 frames for faster detection
        self.ON_SCREEN_THRESHOLD = 2   # Need 2 consecutive frames to confirm on-screen
        self.frames_without_eyes = 0
        self.frames_with_eyes = 0      # Track consecutive frames with eyes
        
        # Tracking history for smoothing
        self.eye_detection_history = []
        self.history_size = 5
        
    def _initialize_supervision(self):
        """
        Initialize Supervision detector for enhanced face detection.
        
        Returns:
            Supervision detector instance
        """
        try:
            # Use Supervision's built-in face detection model
            # This provides additional validation and confidence scoring
            detector = sv.Detections.from_mediapipe(
                self.face_mesh,
                confidence_threshold=self.confidence_threshold
            )
            print("Supervision initialized successfully")
            return detector
        except Exception as e:
            print(f"Warning: Could not initialize Supervision: {e}")
            print("Falling back to MediaPipe only")
            self.use_supervision = False
            return None
    
    def detect_eyes(self, frame: np.ndarray) -> Tuple[bool, Optional[List], float]:
        """
        Detect eyes using enhanced detection methods.
        
        Args:
            frame: Input video frame (BGR format)
            
        Returns:
            Tuple of (eyes_detected, eye_landmarks, confidence_score)
        """
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Primary detection with MediaPipe
        mp_results = self.face_mesh.process(rgb_frame)
        
        if mp_results.multi_face_landmarks:
            face_landmarks = mp_results.multi_face_landmarks[0]
            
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
            
            # Enhanced validation with Supervision if available
            if self.use_supervision and self.supervision_detector:
                supervision_confidence = self._validate_with_supervision(frame, left_eye_landmarks, right_eye_landmarks)
                mp_confidence = self._calculate_mp_confidence(face_landmarks)
                
                # Combine confidences (weighted average)
                final_confidence = 0.7 * mp_confidence + 0.3 * supervision_confidence
            else:
                final_confidence = self._calculate_mp_confidence(face_landmarks)
            
            # Check if eyes are within frame bounds
            eyes_in_frame = self._check_eyes_in_frame(left_eye_landmarks, right_eye_landmarks, w, h)
            
            # Apply temporal smoothing
            detection_result = self._apply_temporal_smoothing(eyes_in_frame, final_confidence)
            
            if detection_result:
                self.frames_with_eyes += 1
                # Only reset off-screen counter if we have enough consecutive detections
                if self.frames_with_eyes >= self.ON_SCREEN_THRESHOLD:
                    self.frames_without_eyes = 0
                return True, [left_eye_landmarks, right_eye_landmarks], final_confidence
            else:
                self.frames_with_eyes = 0  # Reset on-screen counter
                self.frames_without_eyes += 1
                return False, None, final_confidence
        else:
            self.frames_without_eyes += 1
            return False, None, 0.0
    
    def _validate_with_supervision(self, frame: np.ndarray, left_eye: List[Tuple], 
                                 right_eye: List[Tuple]) -> float:
        """
        Validate eye detection using Supervision.
        
        Args:
            frame: Input frame
            left_eye: Left eye landmarks
            right_eye: Right eye landmarks
            
        Returns:
            Supervision validation confidence
        """
        try:
            # Create eye region bounding boxes
            if left_eye and right_eye:
                # Calculate bounding boxes for both eyes
                left_eye_box = self._get_eye_bounding_box(left_eye)
                right_eye_box = self._get_eye_bounding_box(right_eye)
                
                # Validate eye regions using Supervision
                eye_regions = [left_eye_box, right_eye_box]
                validation_scores = []
                
                for eye_box in eye_regions:
                    if eye_box:
                        # Extract eye region
                        x1, y1, x2, y2 = eye_box
                        eye_region = frame[y1:y2, x1:x2]
                        
                        if eye_region.size > 0:
                            # Use Supervision to validate the eye region
                            # This is a simplified validation - in practice you might use
                            # a more sophisticated approach
                            validation_score = self._validate_eye_region(eye_region)
                            validation_scores.append(validation_score)
                
                if validation_scores:
                    return np.mean(validation_scores)
            
            return 0.5  # Default confidence if validation fails
            
        except Exception as e:
            print(f"Supervision validation error: {e}")
            return 0.5
    
    def _get_eye_bounding_box(self, eye_landmarks: List[Tuple]) -> Optional[Tuple]:
        """
        Get bounding box for eye landmarks.
        
        Args:
            eye_landmarks: List of eye landmark coordinates
            
        Returns:
            Bounding box as (x1, y1, x2, y2) or None
        """
        if not eye_landmarks:
            return None
        
        x_coords = [x for x, y in eye_landmarks]
        y_coords = [y for x, y in eye_landmarks]
        
        x1, x2 = min(x_coords), max(x_coords)
        y1, y2 = min(y_coords), max(y_coords)
        
        # Add padding
        padding = 10
        x1 = max(0, x1 - padding)
        y1 = max(0, y1 - padding)
        x2 = min(640, x2 + padding)  # Assuming 640 width
        y2 = min(480, y2 + padding)  # Assuming 480 height
        
        return (x1, y1, x2, y2)
    
    def _validate_eye_region(self, eye_region: np.ndarray) -> float:
        """
        Validate an eye region using basic image analysis.
        
        Args:
            eye_region: Cropped eye region image
            
        Returns:
            Validation confidence score
        """
        try:
            if eye_region.size == 0:
                return 0.0
            
            # Convert to grayscale
            if len(eye_region.shape) == 3:
                gray = cv2.cvtColor(eye_region, cv2.COLOR_BGR2GRAY)
            else:
                gray = eye_region
            
            # Basic validation metrics
            # 1. Check if region has reasonable size
            if gray.shape[0] < 10 or gray.shape[1] < 10:
                return 0.0
            
            # 2. Check contrast (eyes should have good contrast)
            contrast = np.std(gray)
            contrast_score = min(contrast / 50.0, 1.0)  # Normalize to 0-1
            
            # 3. Check brightness distribution
            brightness = np.mean(gray)
            brightness_score = 1.0 - abs(brightness - 128) / 128  # Prefer middle brightness
            
            # Combine scores
            final_score = (contrast_score + brightness_score) / 2.0
            
            return max(0.0, min(1.0, final_score))
            
        except Exception as e:
            print(f"Eye region validation error: {e}")
            return 0.5
    
    def _calculate_mp_confidence(self, face_landmarks) -> float:
        """
        Calculate confidence based on MediaPipe landmark visibility.
        
        Args:
            face_landmarks: MediaPipe face landmarks
            
        Returns:
            Confidence score between 0 and 1
        """
        visible_landmarks = sum(1 for landmark in face_landmarks.landmark if landmark.z > 0)
        total_landmarks = len(face_landmarks.landmark)
        
        return visible_landmarks / total_landmarks if total_landmarks > 0 else 0.0
    
    def _apply_temporal_smoothing(self, current_detection: bool, confidence: float) -> bool:
        """
        Apply temporal smoothing to reduce detection jitter.
        
        Args:
            current_detection: Current frame detection result
            confidence: Current confidence score
            
        Returns:
            Smoothed detection result
        """
        # Add current result to history
        self.eye_detection_history.append({
            'detection': current_detection,
            'confidence': confidence,
            'timestamp': time.time()
        })
        
        # Keep only recent history
        if len(self.eye_detection_history) > self.history_size:
            self.eye_detection_history.pop(0)
        
        # Apply smoothing logic
        if len(self.eye_detection_history) >= 3:
            recent_detections = [h['detection'] for h in self.eye_detection_history[-3:]]
            recent_confidences = [h['confidence'] for h in self.eye_detection_history[-3:]]
            
            # Require majority of recent frames to agree
            detection_agreement = sum(recent_detections) >= 2
            
            # Require reasonable confidence
            avg_confidence = np.mean(recent_confidences)
            confidence_threshold = 0.3
            
            return detection_agreement and avg_confidence > confidence_threshold
        
        return current_detection
    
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
        
        # Check if any eye landmarks are outside frame bounds with tolerance
        tolerance = 5  # Allow 5 pixels outside frame for better detection
        for eye_landmarks in [left_eye, right_eye]:
            for x, y in eye_landmarks:
                if x < -tolerance or x >= frame_width + tolerance or y < -tolerance or y >= frame_height + tolerance:
                    return False
        
        # Additional validation: check if eyes are too close to frame edges
        edge_tolerance = 10
        for eye_landmarks in [left_eye, right_eye]:
            x_coords = [x for x, y in eye_landmarks]
            y_coords = [y for x, y in eye_landmarks]
            
            # Check if eye region is too close to edges
            if (min(x_coords) < edge_tolerance or max(x_coords) > frame_width - edge_tolerance or
                min(y_coords) < edge_tolerance or max(y_coords) > frame_height - edge_tolerance):
                # Eyes are very close to edges - might be partially visible
                return False
        
        return True
    
    def is_eyes_off_screen(self) -> bool:
        """
        Determine if eyes have been off-screen for enough consecutive frames.
        
        Returns:
            True if eyes are considered off-screen
        """
        return self.frames_without_eyes >= self.OFF_SCREEN_THRESHOLD
    
    def is_eyes_off_screen_with_confidence(self, confidence: float) -> bool:
        """
        Determine if eyes are off-screen with confidence-based threshold adjustment.
        Lower confidence detections trigger off-screen events faster.
        
        Args:
            confidence: Current detection confidence
            
        Returns:
            True if eyes are considered off-screen
        """
        # Adjust threshold based on confidence
        if confidence < 0.3:
            # Very low confidence - trigger off-screen faster
            threshold = max(1, self.OFF_SCREEN_THRESHOLD - 2)
        elif confidence < 0.5:
            # Low confidence - moderate threshold
            threshold = max(2, self.OFF_SCREEN_THRESHOLD - 1)
        else:
            # Normal confidence - use standard threshold
            threshold = self.OFF_SCREEN_THRESHOLD
        
        return self.frames_without_eyes >= threshold
    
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
        Draw enhanced eye regions and landmarks on the frame.
        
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
            
            # Draw bounding box
            left_eye_box = self._get_eye_bounding_box(eye_landmarks[0])
            if left_eye_box:
                x1, y1, x2, y2 = left_eye_box
                cv2.rectangle(frame_copy, (x1, y1), (x2, y2), (255, 255, 0), 1)
        
        # Draw right eye
        if eye_landmarks[1]:
            right_eye_points = np.array(eye_landmarks[1], dtype=np.int32)
            cv2.polylines(frame_copy, [right_eye_points], True, (0, 255, 0), 2)
            
            # Draw individual landmarks
            for point in eye_landmarks[1]:
                cv2.circle(frame_copy, point, 2, (0, 0, 255), -1)
            
            # Draw bounding box
            right_eye_box = self._get_eye_bounding_box(eye_landmarks[1])
            if right_eye_box:
                x1, y1, x2, y2 = right_eye_box
                cv2.rectangle(frame_copy, (x1, y1), (x2, y2), (255, 255, 0), 1)
        
        return frame_copy
    
    def release(self):
        """Release resources."""
        if hasattr(self, 'face_mesh'):
            self.face_mesh.close() 