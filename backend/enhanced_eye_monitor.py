"""
Enhanced Eye Movement Monitor - Main Application

This enhanced version can use either the basic MediaPipe detector or
the enhanced detector with Supervision for better accuracy.
"""

import cv2
import numpy as np
import time
import threading
import argparse
from typing import Optional

from eye_detector import EyeDetector
from enhanced_eye_detector import EnhancedEyeDetector
from data_logger import EyeTrackingLogger

class EnhancedEyeMovementMonitor:
    """
    Enhanced eye movement monitor with configurable detection methods.
    """
    
    def __init__(self, use_enhanced_detector: bool = True, confidence_threshold: float = 0.5):
        """
        Initialize the enhanced eye movement monitor.
        
        Args:
            use_enhanced_detector: Whether to use the enhanced detector with Supervision
            confidence_threshold: Minimum confidence for detection
        """
        # Initialize components based on configuration
        if use_enhanced_detector:
            try:
                self.eye_detector = EnhancedEyeDetector(
                    confidence_threshold=confidence_threshold,
                    use_supervision=True
                )
                print("Using enhanced eye detector with Supervision")
            except Exception as e:
                print(f"Warning: Could not initialize enhanced detector: {e}")
                print("Falling back to basic detector")
                self.eye_detector = EyeDetector(confidence_threshold=confidence_threshold)
        else:
            self.eye_detector = EyeDetector(confidence_threshold=confidence_threshold)
            print("Using basic eye detector")
        
        self.data_logger = EyeTrackingLogger()
        
        # Video capture
        self.cap = None
        self.is_monitoring = False
        self.is_running = False
        
        # UI state
        self.status_text = "Ready to start monitoring"
        self.off_screen_duration = 0.0
        self.last_eye_detection_time = None
        
        # Performance metrics
        self.fps_counter = 0
        self.fps_start_time = time.time()
        self.current_fps = 0.0
        
        # Threading
        self.monitoring_thread = None
        
        # UI colors and settings
        self.colors = {
            'eyes_detected': (0, 255, 0),      # Green
            'eyes_off_screen': (0, 0, 255),    # Red
            'neutral': (255, 255, 255),        # White
            'background': (50, 50, 50),        # Dark gray
            'info': (255, 255, 0),             # Yellow
            'warning': (0, 165, 255)           # Orange
        }
        
        # Detection statistics
        self.detection_stats = {
            'total_frames': 0,
            'frames_with_eyes': 0,
            'frames_without_eyes': 0,
            'avg_confidence': 0.0
        }
        
    def start_webcam(self) -> bool:
        """
        Start the webcam capture with enhanced configuration.
        
        Returns:
            True if webcam started successfully, False otherwise
        """
        try:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                print("Error: Could not open webcam")
                return False
            
            # Enhanced webcam properties for better performance
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Reduce latency
            
            # Try to enable auto-focus if available
            self.cap.set(cv2.CAP_PROP_AUTOFOCUS, 1)
            
            print("Webcam started successfully")
            print(f"Resolution: {int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))}x{int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))}")
            print(f"FPS: {int(self.cap.get(cv2.CAP_PROP_FPS))}")
            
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
            
            # Reset statistics
            self.detection_stats = {
                'total_frames': 0,
                'frames_with_eyes': 0,
                'frames_without_eyes': 0,
                'avg_confidence': 0.0
            }
            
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
            
            # Print final statistics
            self._print_detection_stats()
            print("Eye movement monitoring stopped")
    
    def _monitoring_loop(self):
        """Main monitoring loop running in separate thread."""
        while self.is_monitoring and self.is_running:
            if self.cap and self.cap.isOpened():
                ret, frame = self.cap.read()
                if ret:
                    # Process frame for eye detection
                    eyes_detected, eye_landmarks, confidence = self.eye_detector.detect_eyes(frame)
                    
                    # Update statistics
                    self._update_detection_stats(eyes_detected, confidence)
                    
                    # Update status and log events
                    self._update_monitoring_status(eyes_detected, confidence)
                    
                    # Small delay to prevent excessive CPU usage
                    time.sleep(0.033)  # ~30 FPS
    
    def _update_detection_stats(self, eyes_detected: bool, confidence: float):
        """
        Update detection statistics.
        
        Args:
            eyes_detected: Whether eyes were detected
            confidence: Detection confidence
        """
        self.detection_stats['total_frames'] += 1
        
        if eyes_detected:
            self.detection_stats['frames_with_eyes'] += 1
        else:
            self.detection_stats['frames_without_eyes'] += 1
        
        # Update average confidence
        current_avg = self.detection_stats['avg_confidence']
        total_frames = self.detection_stats['total_frames']
        self.detection_stats['avg_confidence'] = (current_avg * (total_frames - 1) + confidence) / total_frames
    
    def _print_detection_stats(self):
        """Print detection statistics."""
        stats = self.detection_stats
        if stats['total_frames'] > 0:
            detection_rate = (stats['frames_with_eyes'] / stats['total_frames']) * 100
            print(f"\nDetection Statistics:")
            print(f"Total frames processed: {stats['total_frames']}")
            print(f"Frames with eyes: {stats['frames_with_eyes']} ({detection_rate:.1f}%)")
            print(f"Frames without eyes: {stats['frames_without_eyes']}")
            print(f"Average confidence: {stats['avg_confidence']:.3f}")
    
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
            else:
                # Eyes detected (first time or continuing)
                self.data_logger.log_eyes_detected(confidence)
            
            self.last_eye_detection_time = current_time
        else:
            if self.eye_detector.is_eyes_off_screen_with_confidence(confidence):
                if self.status_text.startswith("Eyes detected"):
                    # Eyes just went off-screen
                    self.data_logger.log_eyes_off_screen(confidence)
                    self.status_text = "Eyes off-screen"
                
                # Calculate and display real-time off-screen duration
                if self.last_eye_detection_time:
                    self.off_screen_duration = current_time - self.last_eye_detection_time
                    self.status_text = f"Eyes off-screen - Duration: {self.off_screen_duration:.1f}s"
                    
                    # Update the data logger with current duration
                    self.data_logger.update_current_off_screen_duration(self.off_screen_duration)
    
    def _calculate_fps(self):
        """Calculate current FPS."""
        self.fps_counter += 1
        current_time = time.time()
        
        if current_time - self.fps_start_time >= 1.0:
            self.current_fps = self.fps_counter / (current_time - self.fps_start_time)
            self.fps_counter = 0
            self.fps_start_time = current_time
    
    def _draw_ui(self, frame: np.ndarray) -> np.ndarray:
        """
        Draw the enhanced user interface overlay on the frame.
        
        Args:
            frame: Input video frame
            
        Returns:
            Frame with UI overlay
        """
        frame_copy = frame.copy()
        h, w = frame.shape[:2]
        
        # Draw status bar at the top
        status_bar_height = 80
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
                
                # Draw detection rate
                if self.detection_stats['total_frames'] > 0:
                    detection_rate = (self.detection_stats['frames_with_eyes'] / self.detection_stats['total_frames']) * 100
                    detection_text = f"Detection rate: {detection_rate:.1f}% | Avg confidence: {self.detection_stats['avg_confidence']:.2f}"
                    cv2.putText(frame_copy, detection_text, (10, 75), font, 0.5, self.colors['info'], 1)
        
        # Draw FPS counter
        self._calculate_fps()
        fps_text = f"FPS: {self.current_fps:.1f}"
        cv2.putText(frame_copy, fps_text, (w - 120, 25), font, 0.6, self.colors['neutral'], 1)
        
        # Draw control instructions at the bottom
        instruction_y = h - 30
        cv2.rectangle(frame_copy, (0, instruction_y - 20), (w, h), self.colors['background'], -1)
        cv2.putText(frame_copy, "Press 'S' to start/stop monitoring, 'Q' to quit, 'H' for help", 
                   (10, instruction_y), font, 0.5, self.colors['neutral'], 1)
        
        return frame_copy
    
    def _show_help(self):
        """Display help information."""
        help_text = [
            "Eye Movement Monitor - Help",
            "=" * 40,
            "",
            "Controls:",
            "- Press 'S' to start/stop monitoring",
            "- Press 'Q' to quit the application",
            "- Press 'H' to show this help",
            "",
            "Status Indicators:",
            "- Green: Eyes detected",
            "- Red: Eyes off-screen",
            "- Yellow: Information",
            "",
            "Tips for best detection:",
            "- Ensure good lighting",
            "- Face the camera directly",
            "- Keep eyes open and visible",
            "- Maintain reasonable distance from camera"
        ]
        
        # Create help window
        help_window = np.zeros((400, 500, 3), dtype=np.uint8)
        help_window[:] = self.colors['background']
        
        y_offset = 30
        for line in help_text:
            cv2.putText(help_window, line, (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.6, self.colors['neutral'], 1)
            y_offset += 25
        
        cv2.imshow('Help', help_window)
    
    def run(self):
        """Main application loop."""
        print("Starting Enhanced Eye Movement Monitor...")
        print("Press 'S' to start/stop monitoring, 'Q' to quit, 'H' for help")
        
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
                cv2.imshow('Enhanced Eye Movement Monitor', frame)
                
                # Handle key presses
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q') or key == ord('Q'):
                    break
                elif key == ord('s') or key == ord('S'):
                    if self.is_monitoring:
                        self.stop_monitoring()
                    else:
                        self.start_monitoring()
                elif key == ord('h') or key == ord('H'):
                    self._show_help()
        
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
    """Main function to run the enhanced eye movement monitor."""
    parser = argparse.ArgumentParser(description='Enhanced Eye Movement Monitor')
    parser.add_argument('--basic', action='store_true', 
                       help='Use basic detector instead of enhanced detector')
    parser.add_argument('--confidence', type=float, default=0.5,
                       help='Detection confidence threshold (0.0-1.0)')
    
    args = parser.parse_args()
    args.confidence = 0.1
    print(f"Here are the args: {args}")
    
    try:
        monitor = EnhancedEyeMovementMonitor(
            use_enhanced_detector=not args.basic,
            confidence_threshold=args.confidence
        )
        monitor.run()
    except Exception as e:
        print(f"Error running enhanced eye movement monitor: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 