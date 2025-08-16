#!/usr/bin/env python3
"""
Setup Script for Eye Movement Monitor

This script automates the setup process for the eye movement monitor application.
"""

import os
import sys
import subprocess
import platform
import venv

def print_header():
    """Print setup header."""
    print("👁️  Eye Movement Monitor - Setup")
    print("=" * 50)
    print()

def check_python_version():
    """Check Python version compatibility."""
    print("🔍 Checking Python version...")
    
    if sys.version_info < (3, 8):
        print(f"❌ Python 3.8 or higher is required.")
        print(f"Current version: {sys.version}")
        return False
    
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} detected")
    return True

def create_virtual_environment():
    """Create a virtual environment."""
    print("\n🔧 Setting up virtual environment...")
    
    venv_name = "venv"
    
    if os.path.exists(venv_name):
        print(f"✓ Virtual environment '{venv_name}' already exists")
        return venv_name
    
    try:
        print(f"Creating virtual environment '{venv_name}'...")
        venv.create(venv_name, with_pip=True)
        print(f"✓ Virtual environment created successfully")
        return venv_name
    except Exception as e:
        print(f"❌ Failed to create virtual environment: {e}")
        return None

def get_activation_command(venv_path):
    """Get the activation command for the virtual environment."""
    system = platform.system().lower()
    
    if system == "windows":
        return os.path.join(venv_path, "Scripts", "activate.bat")
    else:
        return f"source {os.path.join(venv_path, 'bin', 'activate')}"

def install_dependencies(venv_path):
    """Install required dependencies."""
    print("\n📦 Installing dependencies...")
    
    # Determine pip path
    if platform.system().lower() == "windows":
        pip_path = os.path.join(venv_path, "Scripts", "pip.exe")
    else:
        pip_path = os.path.join(venv_path, "bin", "pip")
    
    try:
        # Upgrade pip first
        print("Upgrading pip...")
        subprocess.run([pip_path, "install", "--upgrade", "pip"], check=True)
        
        # Install requirements
        print("Installing requirements...")
        subprocess.run([pip_path, "install", "-r", "requirements.txt"], check=True)
        
        print("✓ Dependencies installed successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False
    except FileNotFoundError:
        print(f"❌ pip not found at {pip_path}")
        return False

def test_installation(venv_path):
    """Test the installation."""
    print("\n🧪 Testing installation...")
    
    # Determine python path
    if platform.system().lower() == "windows":
        python_path = os.path.join(venv_path, "Scripts", "python.exe")
    else:
        python_path = os.path.join(venv_path, "bin", "python")
    
    try:
        result = subprocess.run([python_path, "test_installation.py"], 
                              capture_output=True, text=True, check=True)
        print("✓ Installation test passed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Installation test failed: {e}")
        if e.stdout:
            print("STDOUT:", e.stdout)
        if e.stderr:
            print("STDERR:", e.stderr)
        return False

def show_next_steps(venv_path):
    """Show next steps for the user."""
    print("\n🎉 Setup completed successfully!")
    print("\nNext steps:")
    print("=" * 30)
    
    activation_cmd = get_activation_command(venv_path)
    
    print("1. Activate the virtual environment:")
    if platform.system().lower() == "windows":
        print(f"   {activation_cmd}")
    else:
        print(f"   {activation_cmd}")
    
    print("\n2. Run the application:")
    print("   python quick_start.py                    # Enhanced version (recommended)")
    print("   python quick_start.py --basic           # Basic version")
    print("   python quick_start.py --test            # Test installation")
    
    print("\n3. Or run directly:")
    print("   python enhanced_eye_monitor.py          # Enhanced version")
    print("   python eye_monitor.py                   # Basic version")
    
    print("\n4. For help:")
    print("   python quick_start.py --help")
    
    print("\n📚 See README.md for detailed documentation")
    print("🐛 For issues, check the troubleshooting section in README.md")

def main():
    """Main setup function."""
    print_header()
    
    # Check Python version
    if not check_python_version():
        print("\n❌ Setup failed: Python version incompatible")
        return False
    
    # Create virtual environment
    venv_path = create_virtual_environment()
    if not venv_path:
        print("\n❌ Setup failed: Could not create virtual environment")
        return False
    
    # Install dependencies
    if not install_dependencies(venv_path):
        print("\n❌ Setup failed: Could not install dependencies")
        return False
    
    # Test installation
    if not test_installation(venv_path):
        print("\n❌ Setup failed: Installation test failed")
        return False
    
    # Show next steps
    show_next_steps(venv_path)
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n👋 Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Setup failed with unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1) 