"""
Data Logging Module

This module handles logging eye tracking events to a CSV file.
It tracks when eyes go on-screen/off-screen and calculates durations.
"""

import csv
import os
import time
from datetime import datetime
from typing import Dict, Any
import pandas as pd

class EyeTrackingLogger:
    """
    A class for logging eye tracking events to CSV format.
    """
    
    def __init__(self, output_file: str = "eye_tracking_data.csv"):
        """
        Initialize the eye tracking logger.
        
        Args:
            output_file: Path to the CSV output file
        """
        self.output_file = output_file
        self.events = []
        self.current_session_start = None
        self.eyes_off_screen_start = None
        self.last_on_screen_time = None  # Track when eyes were last on-screen
        
        # Create CSV file with headers if it doesn't exist
        self._initialize_csv()
    
    def _initialize_csv(self):
        """Initialize the CSV file with headers if it doesn't exist."""
        if not os.path.exists(self.output_file):
            headers = ['timestamp', 'event_type', 'duration_seconds', 'confidence', 'session_id']
            with open(self.output_file, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(headers)
    
    def start_session(self):
        """Start a new tracking session."""
        self.current_session_start = time.time()
        self.last_on_screen_time = time.time()  # Initialize on-screen time
        session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Log session start
        self._log_event("session_start", 0.0, 1.0, session_id)
    
    def end_session(self):
        """End the current tracking session."""
        if self.current_session_start:
            duration = time.time() - self.current_session_start
            session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            self._log_event("session_end", duration, 1.0, session_id)
            self.current_session_start = None
    
    def log_eyes_off_screen(self, confidence: float):
        """
        Log when eyes go off-screen.
        
        Args:
            confidence: Detection confidence score
        """
        if self.eyes_off_screen_start is None:
            self.eyes_off_screen_start = time.time()
            session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            # Calculate duration if we have a previous on-screen time
            duration = 0.0
            if self.last_on_screen_time:
                duration = time.time() - self.last_on_screen_time
            self._log_event("eyes_off_screen", duration, confidence, session_id)
    
    def log_eyes_on_screen(self, confidence: float):
        """
        Log when eyes come back on-screen.
        
        Args:
            confidence: Detection confidence score
        """
        if self.eyes_off_screen_start is not None:
            duration = time.time() - self.eyes_off_screen_start
            session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            self._log_event("eyes_on_screen", duration, confidence, session_id)
            self.eyes_off_screen_start = None
            # Track when eyes came back on-screen
            self.last_on_screen_time = time.time()
    
    def log_eyes_detected(self, confidence: float):
        """
        Log when eyes are detected (for first detection in session or after long absence).
        
        Args:
            confidence: Detection confidence score
        """
        # Update last on-screen time whenever eyes are detected
        self.last_on_screen_time = time.time()
    
    def _log_event(self, event_type: str, duration: float, confidence: float, session_id: str):
        """
        Log an event to the CSV file.
        
        Args:
            event_type: Type of event (eyes_off_screen, eyes_on_screen, etc.)
            duration: Duration of the event in seconds
            confidence: Detection confidence score
            session_id: Unique session identifier
        """
        timestamp = datetime.now().isoformat()
        
        event_data = {
            'timestamp': timestamp,
            'event_type': event_type,
            'duration_seconds': round(duration, 2),
            'confidence': round(confidence, 3),
            'session_id': session_id
        }
        
        # Add to memory
        self.events.append(event_data)
        
        # Write to CSV file
        self._write_to_csv(event_data)
    
    def _write_to_csv(self, event_data: Dict[str, Any]):
        """
        Write an event to the CSV file.
        
        Args:
            event_data: Dictionary containing event data
        """
        try:
            with open(self.output_file, 'a', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=event_data.keys())
                writer.writerow(event_data)
        except Exception as e:
            print(f"Error writing to CSV: {e}")
    
    def get_session_summary(self) -> Dict[str, Any]:
        """
        Get a summary of the current session.
        
        Returns:
            Dictionary containing session statistics
        """
        if not self.current_session_start:
            return {}
        
        current_time = time.time()
        session_duration = current_time - self.current_session_start
        
        # Count events in current session
        session_events = [e for e in self.events if e['session_id'] == 
                         datetime.fromtimestamp(self.current_session_start).strftime("%Y%m%d_%H%M%S")]
        
        off_screen_events = [e for e in session_events if e['event_type'] == 'eyes_off_screen']
        on_screen_events = [e for e in session_events if e['event_type'] == 'eyes_on_screen']
        
        # FIX: Use off_screen_events instead of on_screen_events
        total_off_screen_time = sum(e['duration_seconds'] for e in off_screen_events)
        
        return {
            'session_duration': round(session_duration, 2),
            'total_off_screen_events': len(off_screen_events),
            'total_on_screen_events': len(on_screen_events),
            'total_off_screen_time': round(total_off_screen_time, 2),
            'current_off_screen_duration': round(self._get_current_off_screen_duration(), 2)
        }
    
    def _get_current_off_screen_duration(self) -> float:
        """
        Get the current off-screen duration if eyes are currently off-screen.
        
        Returns:
            Current off-screen duration in seconds, 0 if eyes are on-screen
        """
        if self.eyes_off_screen_start:
            return time.time() - self.eyes_off_screen_start
        return 0.0
    
    def update_current_off_screen_duration(self, duration: float):
        """
        Update the current off-screen duration for real-time tracking.
        
        Args:
            duration: Current off-screen duration in seconds
        """
        if self.eyes_off_screen_start is not None:
            # Update the most recent off-screen event with current duration
            for event in reversed(self.events):
                if event['event_type'] == 'eyes_off_screen' and event['duration_seconds'] == 0.0:
                    event['duration_seconds'] = round(duration, 2)
                    break
    
    def export_summary_report(self, output_file: str = "eye_tracking_summary.txt"):
        """
        Export a summary report of all tracking data.
        
        Args:
            output_file: Path to the summary report file
        """
        try:
            # Read existing data
            if os.path.exists(self.output_file):
                df = pd.read_csv(self.output_file)
                
                # Generate summary statistics
                total_sessions = df['session_id'].nunique()
                total_events = len(df)
                
                off_screen_events = df[df['event_type'] == 'eyes_off_screen']
                on_screen_events = df[df['event_type'] == 'eyes_on_screen']
                
                total_off_screen_time = off_screen_events['duration_seconds'].sum()
                avg_off_screen_duration = off_screen_events['duration_seconds'].mean()
                
                # Write summary report
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write("Eye Tracking Summary Report\n")
                    f.write("=" * 50 + "\n\n")
                    f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                    f.write(f"Total Sessions: {total_sessions}\n")
                    f.write(f"Total Events: {total_events}\n")
                    f.write(f"Off-screen Events: {len(off_screen_events)}\n")
                    f.write(f"On-screen Events: {len(on_screen_events)}\n")
                    f.write(f"Total Off-screen Time: {total_off_screen_time:.2f} seconds\n")
                    f.write(f"Average Off-screen Duration: {avg_off_screen_duration:.2f} seconds\n\n")
                    
                    # Add off-screen event analysis
                    if len(off_screen_events) > 0:
                        f.write("Off-screen Event Analysis:\n")
                        f.write("-" * 30 + "\n")
                        durations = [e['duration_seconds'] for e in off_screen_events]
                        f.write(f"Shortest off-screen: {min(durations):.2f}s\n")
                        f.write(f"Longest off-screen: {max(durations):.2f}s\n")
                        f.write(f"Events with 0.0s duration: {sum(1 for d in durations if d == 0.0)}\n")
                        f.write(f"Events with >0.0s duration: {sum(1 for d in durations if d > 0.0)}\n\n")
                    
                    # Session breakdown
                    f.write("Session Breakdown:\n")
                    f.write("-" * 30 + "\n")
                    for session_id in df['session_id'].unique():
                        session_data = df[df['session_id'] == session_id]
                        session_start = session_data.iloc[0]['timestamp']
                        session_events = len(session_data)
                        f.write(f"Session {session_id}: {session_events} events (started: {session_start})\n")
                
                print(f"Summary report exported to: {output_file}")
            else:
                print("No tracking data found to generate summary report.")
                
        except Exception as e:
            print(f"Error generating summary report: {e}")
    
    def clear_data(self):
        """Clear all tracking data and reset the logger."""
        self.events = []
        self.current_session_start = None
        self.eyes_off_screen_start = None
        self.last_on_screen_time = None
        
        # Remove existing CSV file
        if os.path.exists(self.output_file):
            os.remove(self.output_file)
        
        # Reinitialize CSV
        self._initialize_csv()
        print("All tracking data cleared.") 