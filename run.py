#!/usr/bin/env python3
"""
Compliance QA Pipeline - Quick Start Script

This script helps verify the environment setup and start the API server.
"""

import os
import sys
import subprocess
from pathlib import Path
from dotenv import load_dotenv

def check_env_file():
    """Check if .env file exists and is configured."""
    print("\n[*] Checking environment file...")
    
    if not Path(".env").exists():
        print("[!] .env file not found!")
        print("[*] Creating .env from template...")
        os.system("cp .env.example .env" if sys.platform != "win32" else "copy .env.example .env")
        print("[!] Please fill in .env with your Ollama configuration")
        return False
    
    # Load and verify critical variables
    load_dotenv()
    
    # REQUIRED: Ollama configuration
    required_vars = [
        "OLLAMA_API_BASE",
        "OLLAMA_MODEL_NAME"
    ]
    
    # OPTIONAL: Ollama API key and Azure services
    optional_vars = [
        "OLLAMA_API_KEY",
        "AZURE_SEARCH_ENDPOINT",
        "AZURE_VI_ACCOUNT_ID"
    ]
    
    print("\n[*] Checking REQUIRED variables:")
    missing = []
    for var in required_vars:
        value = os.getenv(var, "").strip()
        if not value or value == "":
            missing.append(var)
            print(f"  [!] Missing: {var}")
        else:
            print(f"  [✓] Found: {var}")
    
    print("\n[*] Checking OPTIONAL variables:")
    for var in optional_vars:
        value = os.getenv(var, "").strip()
        if not value or value == "":
            print(f"  [⊘] Not configured: {var} (optional)")
        else:
            print(f"  [✓] Found: {var}")
    
    if missing:
        print(f"\n[!] Missing {len(missing)} REQUIRED environment variables")
        return False
    
    print("\n[✓] All REQUIRED environment variables configured\n")
    return True

def check_dependencies():
    """Check if all dependencies are installed."""
    print("[*] Checking Python dependencies...")
    
    try:
        import fastapi
        import langchain
        import langgraph
        import azure.identity
        print("[✓] All critical dependencies installed\n")
        return True
    except ImportError as e:
        print(f"[!] Missing dependency: {e}")
        print("[*] Installing dependencies...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-e", "."], check=False)
        return True


def run_tests():
    """Run the test suite."""
    print("[*] Running tests...")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "backend/tests/", "-v", "--tb=short"],
        capture_output=False
    )
    
    if result.returncode != 0:
        print("\n[!] Some tests failed. Check output above.")
        return False
    
    print("\n[✓] All tests passed!\n")
    return True


def start_server():
    """Start the FastAPI server."""
    print("[*] Starting FastAPI server...")
    print("[*] Swagger UI: http://localhost:8000/docs")
    print("[*] ReDoc: http://localhost:8000/redoc")
    print("[*] Press Ctrl+C to stop\n")
    
    subprocess.run([
        sys.executable, "-m", "uvicorn",
        "backend.src.api.server:app",
        "--reload",
        "--port", "8000"
    ])


def main():
    """Main entry point."""
    print("=" * 50)
    print("Compliance QA Pipeline - Quick Start")
    print("=" * 50)
    
    # Check environment
    if not check_env_file():
        print("[!] Please configure .env and run again")
        sys.exit(1)
    
    # Check dependencies
    if not check_dependencies():
        print("[!] Dependency installation failed")
        sys.exit(1)
    
    # Run tests
    if not run_tests():
        print("[!] Tests failed. Fix issues before starting server.")
        sys.exit(1)
    
    # Start server
    try:
        start_server()
    except KeyboardInterrupt:
        print("\n\n[*] Server stopped by user")
        sys.exit(0)


if __name__ == "__main__":
    main()
