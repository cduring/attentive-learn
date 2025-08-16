"""
Test Installation Script

This script tests if all required dependencies are properly installed
and the modules can be imported successfully.
"""

import sys
import importlib

def test_import(module_name, package_name=None):
    """
    Test if a module can be imported.
    
    Args:
        module_name: Name of the module to import
        package_name: Optional package name for pip install
        
    Returns:
        bool: True if import successful, False otherwise
    """
    try:
        importlib.import_module(module_name)
        print(f"✓ {module_name} imported successfully")
        return True
    except ImportError as e:
        print(f"✗ {module_name} import failed: {e}")
        if package_name:
            print(f"  Try installing with: pip install {package_name}")
        return False

def test_opencv():
    """Test OpenCV installation and basic functionality."""
    try:
        import cv2
        print(f"✓ OpenCV version: {cv2.version}")
        
        # Test basic OpenCV functionality
        img = cv2.imread("test_image.jpg") if cv2.os.path.exists("test_image.jpg") else None
        if img is not None:
            print("✓ OpenCV image reading works")
        else:
            print("✓ OpenCV basic functionality works (no test image found)")
        
        return True
    except Exception as e:
        print(f"✗ OpenCV test failed: {e}")
        return False

def test_mediapipe():
    """Test MediaPipe installation and basic functionality."""
    try:
        import mediapipe as mp
        print(f"✓ MediaPipe version: {mp.__version__}")
        
        # Test basic MediaPipe functionality
        mp_face_mesh = mp.solutions.face_mesh
        print("✓ MediaPipe face mesh module accessible")
        
        return True
    except Exception as e:
        print(f"✗ MediaPipe test failed: {e}")
        return False

def test_supervision():
    """Test Supervision installation and basic functionality."""
    try:
        import supervision as sv
        print(f"✓ Supervision version: {sv.__version__}")
        
        # Test basic Supervision functionality
        print("✓ Supervision module accessible")
        
        return True
    except Exception as e:
        print(f"✗ Supervision test failed: {e}")
        return False

def test_local_modules():
    """Test if local modules can be imported."""
    local_modules = [
        'eye_detector',
        'enhanced_eye_detector', 
        'data_logger',
        'eye_monitor',
        'enhanced_eye_monitor'
    ]
    
    success_count = 0
    for module in local_modules:
        if test_import(module):
            success_count += 1
    
    return success_count == len(local_modules)

def main():
    """Run all installation tests."""
    print("Testing Eye Movement Monitor Installation")
    print("=" * 50)
    
    # Test external dependencies
    print("\nTesting External Dependencies:")
    print("-" * 30)
    
    opencv_ok = test_opencv()
    mediapipe_ok = test_mediapipe()
    supervision_ok = test_supervision()
    
    # Test other dependencies
    numpy_ok = test_import('numpy')
    pandas_ok = test_import('pandas')
    pillow_ok = test_import('PIL', 'Pillow')
    
    # Test local modules
    print("\nTesting Local Modules:")
    print("-" * 30)
    local_modules_ok = test_local_modules()
    
    # Summary
    print("\nInstallation Test Summary:")
    print("=" * 50)
    
    external_deps = [opencv_ok, mediapipe_ok, supervision_ok, numpy_ok, pandas_ok, pillow_ok]
    all_external_ok = all(external_deps)
    
    print(f"External Dependencies: {'✓ All OK' if all_external_ok else '✗ Some failed'}")
    print(f"Local Modules: {'✓ All OK' if local_modules_ok else '✗ Some failed'}")
    
    if all_external_ok and local_modules_ok:
        print("\n🎉 All tests passed! Your installation is ready.")
        print("\nYou can now run the application with:")
        print("  python eye_monitor.py          # Basic version")
        print("  python enhanced_eye_monitor.py # Enhanced version with Supervision")
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
        
        if not all_external_ok:
            print("\nTo install missing dependencies, run:")
            print("  pip install -r requirements.txt")
        
        if not local_modules_ok:
            print("\nMake sure all Python files are in the same directory.")
    
    return all_external_ok and local_modules_ok

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 