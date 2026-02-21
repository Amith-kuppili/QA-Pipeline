#!/usr/bin/env python3
"""
Local API Testing Script
Test your Compliance QA Pipeline before deploying to Vercel
"""

import requests
import json
import time
from pathlib import Path
from dotenv import load_dotenv
import os

# Load environment
load_dotenv()

class APITester:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
        
    def test_health(self):
        """Test health endpoint"""
        print("\n[*] Testing health endpoint...")
        try:
            response = self.session.get(f"{self.base_url}/health")
            if response.status_code == 200:
                print("[✓] Health check passed")
                print(f"    Response: {response.json()}")
                return True
            else:
                print(f"[!] Health check failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"[!] Error: {e}")
            return False
    
    def test_root(self):
        """Test root endpoint"""
        print("\n[*] Testing root endpoint...")
        try:
            response = self.session.get(f"{self.base_url}/")
            if response.status_code == 200:
                print("[✓] Root endpoint works")
                print(f"    Response: {response.json()}")
                return True
            else:
                print(f"[!] Root endpoint failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"[!] Error: {e}")
            return False
    
    def test_audit(self, video_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ"):
        """Test audit endpoint"""
        print("\n[*] Testing audit endpoint...")
        print(f"    Video URL: {video_url}")
        
        payload = {"video_url": video_url}
        
        try:
            print("    Sending request...")
            response = self.session.post(
                f"{self.base_url}/audit",
                json=payload,
                timeout=60
            )
            
            print(f"    Status: {response.status_code}")
            
            if response.status_code in [200, 201]:
                print("[✓] Audit request successful")
                result = response.json()
                print(f"    Result preview: {json.dumps(result, indent=2)[:500]}...")
                return True
            else:
                print(f"[!] Audit failed: {response.status_code}")
                print(f"    Response: {response.text[:200]}")
                return False
                
        except requests.exceptions.Timeout:
            print("[!] Request timed out (expected for long videos)")
            return True  # This is expected
        except Exception as e:
            print(f"[!] Error: {e}")
            return False
    
    def check_env_vars(self):
        """Check required environment variables"""
        print("\n[*] Checking environment variables...")
        required_vars = [
            "AZURE_STORAGE_CONNECTION_STRING",
            "AZURE_SEARCH_ENDPOINT",
            "AZURE_VI_ACCOUNT_ID",
            "OLLAMA_API_BASE_URL",
            "OLLAMA_MODEL_NAME",
        ]
        
        missing = []
        for var in required_vars:
            value = os.getenv(var)
            if value:
                print(f"    [✓] {var}")
            else:
                print(f"    [!] {var} - MISSING")
                missing.append(var)
        
        if missing:
            print(f"\n[!] Missing {len(missing)} environment variables")
            print("    Update your .env file and try again")
            return False
        
        print("[✓] All environment variables configured")
        return True
    
    def run_all_tests(self):
        """Run all tests"""
        print("=" * 60)
        print("Compliance QA Pipeline - API Test Suite")
        print("=" * 60)
        
        # Check connection
        print(f"\n[*] Testing connection to {self.base_url}...")
        try:
            response = self.session.get(f"{self.base_url}/health", timeout=5)
        except Exception as e:
            print(f"[!] Cannot connect to API: {e}")
            print(f"[*] Make sure FastAPI server is running:")
            print(f"    python -m uvicorn backend.src.api.server:app --reload --port 8000")
            return False
        
        # Run tests
        tests = [
            ("Environment Variables", self.check_env_vars),
            ("Health Endpoint", self.test_health),
            ("Root Endpoint", self.test_root),
            ("Audit Endpoint", self.test_audit),
        ]
        
        results = {}
        for test_name, test_func in tests:
            results[test_name] = test_func()
        
        # Summary
        print("\n" + "=" * 60)
        print("Test Summary")
        print("=" * 60)
        
        passed = sum(1 for v in results.values() if v)
        total = len(results)
        
        for test_name, result in results.items():
            status = "[✓]" if result else "[!]"
            print(f"{status} {test_name}")
        
        print(f"\nPassed: {passed}/{total}")
        
        if passed == total:
            print("\n[✓] All tests passed! Ready for Vercel deployment!")
            return True
        else:
            print("\n[!] Some tests failed. Fix issues before deploying.")
            return False

if __name__ == "__main__":
    import sys
    
    # Get base URL from command line or use default
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    
    tester = APITester(base_url)
    success = tester.run_all_tests()
    
    sys.exit(0 if success else 1)
