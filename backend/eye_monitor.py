"""
Eye Movement Monitor - Main Application

This is the main application that integrates eye detection, data logging,
and provides a simple UI for monitoring eye movements in real-time.
"""

import cv2
import numpy as np
import time
import threading
from typing import Optional

from eye_detector import EyeDetector
from data_logger import EyeTrackingLogger

class EyeMovementMonitor:
    """
    Main application class for monitoring eye movements.
    """
    
    def __init__(self):
        """Initialize the eye movement monitor."""
        # Initialize components
        self.eye_detector = EyeDetector(confidence_threshold=0.3)
        self.data_logger = EyeTrackingLogger()
        
        # Video capture
        self.cap = None
        self.is_monitoring = False
        self.is_running = False
        
        # UI state
        self.status_text = "Ready to start monitoring"
        self.off_screen_duration = 0.0
        self.last_eye_detection_time = None
        
        # Threading
        self.monitoring_thread = None
        
        # UI colors and settings
        self.colors = {
            'eyes_detected': (0, 255, 0),      # Green
            'eyes_off_screen': (0, 0, 255),    # Red
            'neutral': (255, 255, 255),        # White
            'background': (50, 50, 50)         # Dark gray
        }
        
    def start_webcam(self) -> bool:
        """
        Start the webcam capture.
        
        Returns:
            True if webcam started successfully, False otherwise
        """
        try:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                print("Error: Could not open webcam")
                return False
            
            # Set webcam properties for better performance
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            
            print("Webcam started successfully")
            return True
            
        except Exception as e:
            print(f"Error starting webcam: {e}")
            return False
    
    def start_monitoring(self):
        """Start eye movement monitoring."""
        if not self.is_monitoring and self.cap and self.cap.isOpened():
            self.is_monitoring = True
            self.data_logger.start_session()
            self.status_text = "Monitoring started - Eyes detected"
            self.last_eye_detection_time = time.time()
            
            # Start monitoring in separate thread
            self.monitoring_thread = threading.Thread(target=self._monitoring_loop)
            self.monitoring_thread.daemon = True
            self.monitoring_thread.start()
            
            print("Eye movement monitoring started")
    
    def stop_monitoring(self):
        """Stop eye movement monitoring."""
        if self.is_monitoring:
            self.is_monitoring = False
            self.data_logger.end_session()
            self.status_text = "Monitoring stopped"
            
            if self.monitoring_thread:
                self.monitoring_thread.join(timeout=1.0)
            
            print("Eye movement monitoring stopped")
    
    def _monitoring_loop(self):
        """Main monitoring loop running in separate thread."""
        while self.is_monitoring and self.is_running:
            if self.cap and self.cap.isOpened():
                ret, frame = self.cap.read()
                if ret:
                    # Process frame for eye detection
                    eyes_detected, eye_landmarks, confidence = self.eye_detector.detect_eyes(frame)
                    
                    # Update status and log events
                    self._update_monitoring_status(eyes_detected, confidence)
                    
                    # Small delay to prevent excessive CPU usage
                    time.sleep(0.033)  # ~30 FPS
    
    def _update_monitoring_status(self, eyes_detected: bool, confidence: float):
        """
        Update monitoring status based on eye detection results.
        
        Args:
            eyes_detected: Whether eyes were detected in the frame
            confidence: Detection confidence score
        """
        current_time = time.time()
        
        if eyes_detected:
            if self.status_text.startswith("Eyes off-screen"):
                # Eyes came back on-screen
                self.data_logger.log_eyes_on_screen(confidence)
                self.status_text = f"Eyes detected (Confidence: {confidence:.2f})"
                self.off_screen_duration = 0.0
            
            self.last_eye_detection_time = current_time
        else:
            if self.eye_detector.is_eyes_off_screen():
                if self.status_text.startswith("Eyes detected"):
                    # Eyes just went off-screen
                    self.data_logger.log_eyes_off_screen(confidence)
                    self.status_text = "Eyes off-screen"
                
                # Calculate off-screen duration
                if self.last_eye_detection_time:
                    self.off_screen_duration = current_time - self.last_eye_detection_time
                    self.status_text = f"Eyes off-screen - Duration: {self.off_screen_duration:.1f}s"
    
    def _draw_ui(self, frame: np.ndarray) -> np.ndarray:
        """
        Draw the user interface overlay on the frame.
        
        Args:
            frame: Input video frame
            
        Returns:
            Frame with UI overlay
        """
        frame_copy = frame.copy()
        h, w = frame.shape[:2]
        
        # Draw status bar at the top
        status_bar_height = 60
        cv2.rectangle(frame_copy, (0, 0), (w, status_bar_height), self.colors['background'], -1)
        
        # Draw status text
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.7
        thickness = 2
        
        # Determine text color based on status
        if "Eyes detected" in self.status_text:
            text_color = self.colors['eyes_detected']
        elif "Eyes off-screen" in self.status_text:
            text_color = self.colors['eyes_off_screen']
        else:
            text_color = self.colors['neutral']
        
        # Draw main status text
        cv2.putText(frame_copy, self.status_text, (10, 35), font, font_scale, text_color, thickness)
        
        # Draw session summary if monitoring
        if self.is_monitoring:
            summary = self.data_logger.get_session_summary()
            if summary:
                summary_text = f"Session: {summary.get('session_duration', 0)}s | Off-screen events: {summary.get('total_off_screen_events', 0)}"
                cv2.putText(frame_copy, summary_text, (10, 55), font, 0.5, self.colors['neutral'], 1)
        
        # Draw control instructions at the bottom
        instruction_y = h - 30
        cv2.rectangle(frame_copy, (0, instruction_y - 20), (w, h), self.colors['background'], -1)
        cv2.putText(frame_copy, "Press 'S' to start/stop monitoring, 'Q' to quit", 
                   (10, instruction_y), font, 0.5, self.colors['neutral'], 1)
        
        return frame_copy
    
    def run(self):
        """Main application loop."""
        print("Starting Eye Movement Monitor...")
        print("Press 'S' to start/stop monitoring, 'Q' to quit")
        
        if not self.start_webcam():
            print("Failed to start webcam. Exiting.")
            return
        
        self.is_running = True
        
        try:
            while self.is_running:
                ret, frame = self.cap.read()
                if not ret:
                    print("Error reading frame from webcam")
                    break
                
                # Process frame for eye detection (if monitoring)
                if self.is_monitoring:
                    eyes_detected, eye_landmarks, confidence = self.eye_detector.detect_eyes(frame)
                    
                    # Draw eye regions if detected
                    if eyes_detected and eye_landmarks:
                        frame = self.eye_detector.draw_eye_regions(frame, eye_landmarks)
                
                # Draw UI overlay
                frame = self._draw_ui(frame)
                
                # Display the frame
                cv2.imshow('Eye Movement Monitor', frame)
                
                # Handle key presses
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q') or key == ord('Q'):
                    break
                elif key == ord('s') or key == ord('S'):
                    if self.is_monitoring:
                        self.stop_monitoring()
                    else:
                        self.start_monitoring()
        
        except KeyboardInterrupt:
            print("\nInterrupted by user")
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources."""
        print("Cleaning up...")
        
        # Stop monitoring
        if self.is_monitoring:
            self.stop_monitoring()
        
        # Release webcam
        if self.cap:
            self.cap.release()
        
        # Release eye detector
        if self.eye_detector:
            self.eye_detector.release()
        
        # Close all windows
        cv2.destroyAllWindows()
        
        # Export summary report
        try:
            self.data_logger.export_summary_report()
        except Exception as e:
            print(f"Error exporting summary report: {e}")
        
        print("Cleanup complete. Goodbye!")

def main():
    """Main function to run the eye movement monitor."""
    try:
        monitor = EyeMovementMonitor()
        monitor.run()
    except Exception as e:
        print(f"Error running eye movement monitor: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 