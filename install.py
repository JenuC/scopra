#!/usr/bin/env python3
"""
Installation script for Scopra with NumPy/OpenCV compatibility handling
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"Running: {description}")
    print(f"Command: {command}")
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed:")
        print(f"  Error: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("✗ Python 3.8 or higher is required")
        return False
    print(f"✓ Python {version.major}.{version.minor}.{version.micro} is compatible")
    return True

def detect_numpy_version():
    """Detect current NumPy version if installed"""
    try:
        import numpy as np
        version = np.__version__
        print(f"Current NumPy version: {version}")
        return version
    except ImportError:
        print("NumPy not installed")
        return None

def install_compatible_versions():
    """Install compatible versions based on detected NumPy"""
    current_numpy = detect_numpy_version()
    
    if current_numpy and current_numpy.startswith('2'):
        print("Detected NumPy 2.x - using compatible requirements")
        requirements_file = "requirements_numpy2.txt"
    else:
        print("Using standard requirements (NumPy 1.x compatible)")
        requirements_file = "requirements.txt"
    
    # Uninstall conflicting packages first
    print("\nCleaning up existing packages...")
    run_command(f"{sys.executable} -m pip uninstall -y opencv-python opencv-python-headless numpy", 
                "Uninstalling existing OpenCV and NumPy")
    
    # Install from appropriate requirements file
    if Path(requirements_file).exists():
        success = run_command(f"{sys.executable} -m pip install -r {requirements_file}", 
                             f"Installing from {requirements_file}")
    else:
        print(f"✗ Requirements file {requirements_file} not found")
        return False
    
    return success

def test_imports():
    """Test if all required packages can be imported"""
    print("\nTesting imports...")
    
    try:
        import numpy as np
        print(f"✓ NumPy {np.__version__} imported successfully")
    except ImportError as e:
        print(f"✗ NumPy import failed: {e}")
        return False
    
    try:
        import cv2
        print(f"✓ OpenCV {cv2.__version__} imported successfully")
    except ImportError as e:
        print(f"✗ OpenCV import failed: {e}")
        return False
    
    try:
        import fastapi
        print(f"✓ FastAPI imported successfully")
    except ImportError as e:
        print(f"✗ FastAPI import failed: {e}")
        return False
    
    try:
        import tomllib
        print(f"✓ TOML support available")
    except ImportError:
        try:
            import tomli
            print(f"✓ TOML support available (tomli)")
        except ImportError as e:
            print(f"✗ TOML support missing: {e}")
            return False
    
    return True

def create_sample_config():
    """Create sample configuration if it doesn't exist"""
    if not Path("config.toml").exists():
        print("\nCreating sample configuration...")
        run_command(f"{sys.executable} main.py --create-config", "Creating sample config")
    else:
        print("✓ Configuration file already exists")

def main():
    """Main installation function"""
    print("Scopra Installation Script")
    print("=" * 40)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install compatible versions
    if not install_compatible_versions():
        print("\nInstallation failed. Please try manual installation:")
        print("1. pip uninstall opencv-python numpy")
        print("2. pip install -r requirements.txt")
        sys.exit(1)
    
    # Test imports
    if not test_imports():
        print("\nImport test failed. Please check the installation.")
        sys.exit(1)
    
    # Create sample config
    create_sample_config()
    
    print("\n" + "=" * 40)
    print("✓ Installation completed successfully!")
    print("\nNext steps:")
    print("1. Start the server: python main.py")
    print("2. Test the system: python test_scopra.py")
    print("3. View API docs: http://localhost:8000/docs")

if __name__ == "__main__":
    main() 