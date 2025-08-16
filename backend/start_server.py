#!/usr/bin/env python3
"""
Startup script for the Eye Tracking API Server

This script provides an easy way to start the eye tracking server
with proper error handling and setup instructions.
"""

import sys
import os
import subprocess
import time

def check_dependencies():
    """Check if required Python packages are installed."""
    required_packages = ['flask', 'flask_cors', 'cv2', 'mediapipe', 'supervision']
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'cv2':
                import cv2
            elif package == 'flask_cors':
                import flask_cors
            else:
                __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    return missing_packages

def install_dependencies():
    """Install missing dependencies."""
    print("Installing missing dependencies...")
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def start_server():
    """Start the Flask server."""
    print("🚀 Starting Eye Tracking API Server...")
    print("=" * 50)
    
    try:
        # Import and start the Flask app
        from app import app
        
        print("✅ Server started successfully!")
        print("🌐 Server will be available at: http://localhost:6000")
        print("📱 React app should connect to: http://localhost:6000")
        print("=" * 50)
        print("📋 Available API endpoints:")
        print("   - POST /api/start-tracking")
        print("   - POST /api/stop-tracking")
        print("   - GET  /api/attention-data")
        print("   - GET  /api/status")
        print("   - GET  /video-feed")
        print("   - GET  /api/health")
        print("=" * 50)
        print("🔄 Server is running... Press Ctrl+C to stop")
        print("=" * 50)
        
        # Start the Flask app
        app.run(debug=True, host='0.0.0.0', port=6000)
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("💡 Make sure you're in the backend directory and all dependencies are installed")
        return False
    except Exception as e:
        print(f"❌ Failed to start server: {e}")
        return False

def main():
    """Main function to start the server."""
    print("🎯 Eye Tracking API Server Setup")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists('app.py'):
        print("❌ Error: app.py not found!")
        print("💡 Please run this script from the backend directory")
        sys.exit(1)
    
    # Check dependencies
    print("🔍 Checking dependencies...")
    missing_packages = check_dependencies()
    
    if missing_packages:
        print(f"❌ Missing packages: {', '.join(missing_packages)}")
        print("📦 Installing dependencies...")
        
        if not install_dependencies():
            print("❌ Failed to install dependencies. Please install manually:")
            print("   pip install -r requirements.txt")
            sys.exit(1)
        
        # Check again after installation
        missing_packages = check_dependencies()
        if missing_packages:
            print(f"❌ Still missing packages: {', '.join(missing_packages)}")
            sys.exit(1)
    
    print("✅ All dependencies are installed!")
    
    # Start the server
    if not start_server():
        sys.exit(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n🛑 Server stopped by user")
        print("👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)
