#!/usr/bin/env python3
"""
Dependency Installation Script
Installs the required packages for the WebSocket + Redis system
"""

import subprocess
import sys
import os
from pathlib import Path

def install_package(package):
    """Install a single package"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install {package}: {e}")
        return False

def install_from_requirements(requirements_file):
    """Install from requirements file"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", requirements_file])
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install from {requirements_file}: {e}")
        return False

def main():
    print("🔧 Installing dependencies for WebSocket + Redis system...")
    
    # Essential packages for WebSocket system
    essential_packages = [
        "fastapi==0.104.1",
        "uvicorn[standard]==0.24.0", 
        "pydantic==2.5.0",
        "redis==5.0.1",
        "websockets==12.0",
        "python-dotenv==1.0.0",
        "requests==2.31.0"
    ]
    
    # Optional packages (for full system)
    optional_packages = [
        "numpy==1.25.2",
        "pandas==2.1.4"
    ]
    
    # Database packages (only if needed)
    database_packages = [
        "SQLAlchemy==2.0.23",
        "psycopg2-binary==2.9.9"
    ]
    
    print("\n📦 Installing essential packages...")
    failed_essential = []
    for package in essential_packages:
        print(f"Installing {package}...")
        if not install_package(package):
            failed_essential.append(package)
    
    print("\n📦 Installing optional packages...")
    failed_optional = []
    for package in optional_packages:
        print(f"Installing {package}...")
        if not install_package(package):
            failed_optional.append(package)
    
    # Ask about database packages
    install_db = input("\n❓ Install database packages (SQLAlchemy, PostgreSQL)? (y/N): ").lower().startswith('y')
    
    failed_db = []
    if install_db:
        print("\n📦 Installing database packages...")
        for package in database_packages:
            print(f"Installing {package}...")
            if not install_package(package):
                failed_db.append(package)
    
    # Summary
    print("\n" + "="*50)
    print("📊 INSTALLATION SUMMARY")
    print("="*50)
    
    if not failed_essential:
        print("✅ Essential packages: ALL INSTALLED")
    else:
        print(f"❌ Essential packages failed: {len(failed_essential)}")
        for pkg in failed_essential:
            print(f"   • {pkg}")
    
    if not failed_optional:
        print("✅ Optional packages: ALL INSTALLED")
    else:
        print(f"⚠️ Optional packages failed: {len(failed_optional)}")
    
    if install_db:
        if not failed_db:
            print("✅ Database packages: ALL INSTALLED")
        else:
            print(f"❌ Database packages failed: {len(failed_db)}")
    
    # Check if we can start the system
    if not failed_essential:
        print("\n🎉 Ready to start the WebSocket system!")
        print("\nNext steps:")
        print("1. python start_complete_system.py")
        print("2. Open another terminal and start frontend")
        return True
    else:
        print("\n❌ Cannot start system - essential packages failed")
        print("Please fix the installation errors above")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
