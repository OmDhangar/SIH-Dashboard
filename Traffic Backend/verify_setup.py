#!/usr/bin/env python3
"""
Setup Verification Script
Checks if all dependencies and files are ready for the WebSocket + Redis system
"""

import os
import sys
import subprocess
import importlib
from pathlib import Path

class SetupVerifier:
    def __init__(self):
        self.backend_dir = Path(__file__).parent
        self.frontend_dir = self.backend_dir.parent / "quantum-junction-gui-main"
        self.issues = []
        self.warnings = []
    
    def check_python_version(self):
        """Check Python version"""
        version = sys.version_info
        if version.major < 3 or (version.major == 3 and version.minor < 8):
            self.issues.append("Python 3.8+ required")
            return False
        print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    
    def check_python_packages(self):
        """Check required Python packages"""
        required_packages = [
            'fastapi',
            'uvicorn',
            'redis',
            'websockets',
            'pydantic',
            'asyncio'
        ]
        
        missing = []
        for package in required_packages:
            try:
                importlib.import_module(package)
                print(f"✅ {package}")
            except ImportError:
                missing.append(package)
                print(f"❌ {package}")
        
        if missing:
            self.issues.append(f"Missing Python packages: {', '.join(missing)}")
            print(f"\n💡 Install with: pip install {' '.join(missing)}")
            return False
        
        return True
    
    def check_redis_availability(self):
        """Check if Redis is available"""
        redis_available = False
        
        # Check Docker
        try:
            result = subprocess.run(['docker', '--version'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print("✅ Docker available (for Redis)")
                redis_available = True
        except:
            print("❌ Docker not available")
        
        # Check local Redis
        try:
            result = subprocess.run(['redis-server', '--version'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print("✅ Redis server available")
                redis_available = True
        except:
            print("❌ Redis server not available")
        
        if not redis_available:
            self.issues.append("Redis not available (need Docker or Redis server)")
            return False
        
        return True
    
    def check_backend_files(self):
        """Check if all backend files exist"""
        required_files = [
            'fastapi_main.py',
            'enhanced_websocket_service.py',
            'realtime_status_handler.py',
            'websocket_endpoints.py',
            'websocket_integration.py',
            'enhanced_simulation_service.py',
            'redis_service.py'
        ]
        
        missing = []
        for file in required_files:
            file_path = self.backend_dir / file
            if file_path.exists():
                print(f"✅ {file}")
            else:
                missing.append(file)
                print(f"❌ {file}")
        
        if missing:
            self.issues.append(f"Missing backend files: {', '.join(missing)}")
            return False
        
        return True
    
    def check_frontend_setup(self):
        """Check frontend setup"""
        if not self.frontend_dir.exists():
            self.issues.append(f"Frontend directory not found: {self.frontend_dir}")
            return False
        
        print(f"✅ Frontend directory: {self.frontend_dir}")
        
        # Check package.json
        package_json = self.frontend_dir / "package.json"
        if not package_json.exists():
            self.issues.append("Frontend package.json not found")
            return False
        
        print("✅ package.json found")
        
        # Check if dependencies are installed
        node_modules = self.frontend_dir / "node_modules"
        if not node_modules.exists():
            self.warnings.append("Frontend dependencies not installed (run 'npm install')")
            print("⚠️ node_modules not found")
        else:
            print("✅ node_modules found")
        
        # Check for our new WebSocket hooks
        hooks_dir = self.frontend_dir / "src" / "hooks"
        websocket_hooks = [
            "useWebSocketTraffic.ts",
            "useHybridTrafficData.ts"
        ]
        
        for hook in websocket_hooks:
            hook_path = hooks_dir / hook
            if hook_path.exists():
                print(f"✅ {hook}")
            else:
                self.warnings.append(f"WebSocket hook missing: {hook}")
                print(f"⚠️ {hook}")
        
        return True
    
    def check_environment(self):
        """Check environment configuration"""
        env_file = self.backend_dir / ".env"
        if env_file.exists():
            print("✅ .env file found")
        else:
            self.warnings.append(".env file not found (using defaults)")
            print("⚠️ .env file not found")
        
        # Check environment variables
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
        print(f"📡 Redis URL: {redis_url}")
        
        return True
    
    def run_verification(self):
        """Run all verification checks"""
        print("🔍 SETUP VERIFICATION")
        print("="*50)
        
        checks = [
            ("Python Version", self.check_python_version),
            ("Python Packages", self.check_python_packages),
            ("Redis Availability", self.check_redis_availability),
            ("Backend Files", self.check_backend_files),
            ("Frontend Setup", self.check_frontend_setup),
            ("Environment", self.check_environment)
        ]
        
        print("\n📋 CHECKING REQUIREMENTS:")
        print("-" * 30)
        
        all_passed = True
        for check_name, check_func in checks:
            print(f"\n🔍 {check_name}:")
            try:
                result = check_func()
                if not result:
                    all_passed = False
            except Exception as e:
                print(f"❌ Error during {check_name}: {e}")
                all_passed = False
        
        # Summary
        print("\n" + "="*50)
        print("📊 VERIFICATION SUMMARY")
        print("="*50)
        
        if self.issues:
            print("❌ CRITICAL ISSUES:")
            for issue in self.issues:
                print(f"   • {issue}")
        
        if self.warnings:
            print("\n⚠️ WARNINGS:")
            for warning in self.warnings:
                print(f"   • {warning}")
        
        if all_passed and not self.issues:
            print("\n🎉 SETUP VERIFICATION PASSED!")
            print("\n🚀 NEXT STEPS:")
            print("1. Run: python start_complete_system.py")
            print("2. In another terminal: cd quantum-junction-gui-main && npm run dev")
            print("3. Open: http://localhost:5173")
            print("\n🧪 OPTIONAL TESTING:")
            print("- Run: python test_websocket_connection.py")
        else:
            print("\n❌ SETUP VERIFICATION FAILED!")
            print("Please fix the issues above before starting the system.")
        
        return all_passed and not self.issues

def main():
    """Main verification function"""
    verifier = SetupVerifier()
    success = verifier.run_verification()
    return success

if __name__ == "__main__":
    try:
        result = main()
        sys.exit(0 if result else 1)
    except KeyboardInterrupt:
        print("\n🛑 Verification interrupted by user")
        sys.exit(1)
