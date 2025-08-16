#!/usr/bin/env python3
"""
Quick Start Script for Eye Movement Monitor

This script provides an easy way to start the eye movement monitor
with different configurations and options.
"""

import sys
import os
import subprocess
import argparse

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required.")
        print(f"Current version: {sys.version}")
        return False
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True

def check_dependencies():
    """Check if required dependencies are installed."""
    try:
        import cv2
        import mediapipe
        import supervision
        import numpy
        import pandas
        print("✓ All required dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please install dependencies with: pip install -r requirements.txt")
        return False

def run_application(app_type="enhanced", confidence=0.5):
    """
    Run the eye movement monitor application.
    
    Args:
        app_type: Type of application ('basic', 'enhanced', or 'test')
        confidence: Detection confidence threshold
    """
    if app_type == "test":
        print("🧪 Running installation test...")
        subprocess.run([sys.executable, "test_installation.py"])
        return
    
    if app_type == "basic":
        print("📱 Starting basic eye movement monitor...")
        script = "eye_monitor.py"
    else:
        print("🚀 Starting enhanced eye movement monitor with Supervision...")
        script = "enhanced_eye_monitor.py"
        if confidence != 0.5:
            subprocess.run([sys.executable, script, "--confidence", str(confidence)])
            return
    
    # Check if script exists
    if not os.path.exists(script):
        print(f"❌ Script {script} not found!")
        return
    
    try:
        subprocess.run([sys.executable, script])
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"❌ Error running application: {e}")

def show_help():
    """Show help information."""
    help_text = """
Eye Movement Monitor - Quick Start
==================================

This script helps you quickly start the eye movement monitor application.

Usage:
  python quick_start.py [options]

Options:
  --basic              Use basic detector (MediaPipe only)
  --enhanced           Use enhanced detector with Supervision (default)
  --test               Run installation test
  --confidence FLOAT   Set detection confidence threshold (0.0-1.0)
  --help               Show this help message

Examples:
  python quick_start.py                    # Start enhanced version
  python quick_start.py --basic           # Start basic version
  python quick_start.py --confidence 0.7  # Start with 70% confidence
  python quick_start.py --test            # Test installation

For more information, see README.md
"""
    print(help_text)

def main():
    """Main function."""
    parser = argparse.ArgumentParser(
        description="Quick Start for Eye Movement Monitor",
        add_help=False
    )
    parser.add_argument('--basic', action='store_true',
                       help='Use basic detector')
    parser.add_argument('--enhanced', action='store_true',
                       help='Use enhanced detector (default)')
    parser.add_argument('--test', action='store_true',
                       help='Run installation test')
    parser.add_argument('--confidence', type=float, default=0.5,
                       help='Detection confidence threshold (0.0-1.0)')
    parser.add_argument('--help', action='store_true',
                       help='Show help message')
    
    args = parser.parse_args()
    
    if args.help:
        show_help()
        return
    
    print("👁️  Eye Movement Monitor - Quick Start")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        return
    
    # Check dependencies
    if not check_dependencies():
        return
    
    # Determine application type
    if args.test:
        app_type = "test"
    elif args.basic:
        app_type = "basic"
    else:
        app_type = "enhanced"
    
    # Validate confidence
    if not 0.0 <= args.confidence <= 1.0:
        print("❌ Confidence must be between 0.0 and 1.0")
        return
    
    print(f"⚙️  Configuration: {app_type} detector, confidence: {args.confidence}")
    print()
    
    # Run the application
    run_application(app_type, args.confidence)

if __name__ == "__main__":
    main() 