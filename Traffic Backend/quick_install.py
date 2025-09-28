#!/usr/bin/env python3
"""
Quick install script for essential dependencies
"""

import subprocess
import sys

def install_essential():
    """Install only the most essential packages"""
    essential = [
        "fastapi",
        "uvicorn[standard]", 
        "pydantic",
        "python-dotenv"
    ]
    
    print("🚀 Installing essential packages for basic FastAPI...")
    
    for package in essential:
        print(f"Installing {package}...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ {package} installed")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install {package}: {e}")
            return False
    
    print("\n🎉 Essential packages installed!")
    print("You can now try starting the basic FastAPI server:")
    print("python -m uvicorn fastapi_main:app --host 0.0.0.0 --port 8000 --reload")
    
    return True

if __name__ == "__main__":
    success = install_essential()
    sys.exit(0 if success else 1)
