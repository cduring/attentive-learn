#!/usr/bin/env python3
"""
Simple test script to verify backend functionality
"""

import sys
import os

def test_imports():
    """Test if all required modules can be imported."""
    print("Testing imports...")
    
    try:
        import flask
        print("✅ Flask imported successfully")
    except ImportError as e:
        print(f"❌ Flask import failed: {e}")
        return False
    
    try:
        import flask_cors
        print("✅ Flask-CORS imported successfully")
    except ImportError as e:
        print(f"❌ Flask-CORS import failed: {e}")
        return False
    
    try:
        import cv2
        print("✅ OpenCV imported successfully")
    except ImportError as e:
        print(f"❌ OpenCV import failed: {e}")
        return False
    
    try:
        import mediapipe
        print("✅ MediaPipe imported successfully")
    except ImportError as e:
        print(f"❌ MediaPipe import failed: {e}")
        return False
    
    try:
        import supervision
        print("✅ Supervision imported successfully")
    except ImportError as e:
        print(f"❌ Supervision import failed: {e}")
        return False
    
    return True

def test_app_creation():
    """Test if the Flask app can be created."""
    print("\nTesting Flask app creation...")
    
    try:
        # Temporarily modify sys.path to include current directory
        current_dir = os.path.dirname(os.path.abspath(__file__))
        if current_dir not in sys.path:
            sys.path.insert(0, current_dir)
        
        from app import app
        print("✅ Flask app created successfully")
        print(f"✅ App name: {app.name}")
        return True
    except Exception as e:
        print(f"❌ Flask app creation failed: {e}")
        return False

def test_routes():
    """Test if basic routes are accessible."""
    print("\nTesting route registration...")
    
    try:
        from app import app
        
        # Check if routes are registered
        routes = [str(rule) for rule in app.url_map.iter_rules()]
        print(f"✅ Found {len(routes)} routes:")
        for route in routes:
            print(f"   - {route}")
        
        return True
    except Exception as e:
        print(f"❌ Route testing failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🧪 Backend Testing Suite")
    print("=" * 40)
    
    # Test imports
    if not test_imports():
        print("\n❌ Import tests failed. Please install missing dependencies.")
        return False
    
    # Test app creation
    if not test_app_creation():
        print("\n❌ App creation test failed.")
        return False
    
    # Test routes
    if not test_routes():
        print("\n❌ Route testing failed.")
        return False
    
    print("\n🎉 All tests passed! Backend is ready to run.")
    print("\nTo start the server, run:")
    print("   python3 app.py")
    print("   or")
    print("   python3 start_server.py")
    print("   (Server will run on port 6000)")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
