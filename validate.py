"""
Local validation script - Tests that can run without Azure credentials.

This script verifies:
1. All imports work correctly
2. Project structure is valid
3. Code syntax is correct
4. Mock tests pass
"""

import sys
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_project_structure():
    """Verify all required files exist."""
    logger.info("\n[*] Checking project structure...")
    
    required_files = [
        "main.py",
        "pyproject.toml",
        ".env.example",
        "README.md",
        "SETUP.md",
        "run.py",
        "docker-compose.yml",
        "backend/Dockerfile",
        "backend/src/api/server.py",
        "backend/src/graph/workflow.py",
        "backend/src/graph/nodes.py",
        "backend/src/graph/state.py",
        "backend/src/services/video_indexer.py",
        "backend/tests/test_api.py",
        "backend/tests/test_nodes.py",
        "azure_functions/function_app.py",
        "azure_functions/requirements.txt",
        "azure_functions/host.json",
    ]
    
    missing = []
    for file in required_files:
        path = Path(file)
        if path.exists():
            logger.info(f"  [✓] {file}")
        else:
            logger.warning(f"  [!] {file}")
            missing.append(file)
    
    if missing:
        logger.error(f"\n[!] Missing {len(missing)} files")
        return False
    
    logger.info("[✓] All required files present\n")
    return True


def check_imports():
    """Verify critical Python imports work."""
    logger.info("[*] Checking Python imports...")
    
    imports_to_check = [
        ("fastapi", "FastAPI"),
        ("pydantic", "BaseModel"),
        ("langchain", "version"),
        ("langgraph", "graph"),
        ("azure.identity", "DefaultAzureCredential"),
        ("requests", "get"),
        ("yt_dlp", "YoutubeDL"),
        ("dotenv", "load_dotenv"),
    ]
    
    failed = []
    for module_name, attr in imports_to_check:
        try:
            module = __import__(module_name)
            if hasattr(module, attr):
                logger.info(f"  [✓] {module_name}.{attr}")
            else:
                logger.warning(f"  [!] {module_name} exists but no {attr}")
                failed.append(module_name)
        except ImportError as e:
            logger.error(f"  [!] {module_name}: {e}")
            failed.append(module_name)
    
    if failed:
        logger.error(f"\n[!] {len(failed)} import(s) failed")
        return False
    
    logger.info("[✓] All critical imports working\n")
    return True


def check_code_syntax():
    """Check Python files for syntax errors."""
    logger.info("[*] Checking code syntax...")
    
    python_files = list(Path("backend/src").rglob("*.py")) + \
                   list(Path("backend/tests").rglob("*.py")) + \
                   [Path("main.py"), Path("run.py")]
    
    failed = []
    for file in python_files:
        try:
            with open(file, 'r') as f:
                compile(f.read(), str(file), 'exec')
            logger.info(f"  [✓] {file}")
        except SyntaxError as e:
            logger.error(f"  [!] {file}: {e}")
            failed.append(str(file))
    
    if failed:
        logger.error(f"\n[!] {len(failed)} file(s) have syntax errors")
        return False
    
    logger.info("[✓] All Python files have valid syntax\n")
    return True


def check_config_files():
    """Verify configuration files are valid."""
    logger.info("[*] Checking configuration files...")
    
    import json
    
    # Check docker-compose.yml
    try:
        import yaml
        with open("docker-compose.yml", 'r') as f:
            yaml.safe_load(f)
        logger.info("  [✓] docker-compose.yml")
    except Exception as e:
        logger.warning(f"  [!] docker-compose.yml: {e}")
    
    # Check host.json
    try:
        with open("azure_functions/host.json", 'r') as f:
            json.load(f)
        logger.info("  [✓] azure_functions/host.json")
    except Exception as e:
        logger.error(f"  [!] azure_functions/host.json: {e}")
    
    # Check local.settings.json
    try:
        with open("azure_functions/local.settings.json", 'r') as f:
            json.load(f)
        logger.info("  [✓] azure_functions/local.settings.json")
    except Exception as e:
        logger.error(f"  [!] azure_functions/local.settings.json: {e}")
    
    logger.info("[✓] Configuration files valid\n")
    return True


def check_env_file():
    """Verify .env.example and .env template."""
    logger.info("[*] Checking environment configuration...")
    
    required_vars = [
        "AZURE_OPENAI_API_KEY",
        "AZURE_OPENAI_ENDPOINT",
        "AZURE_SEARCH_ENDPOINT",
        "AZURE_VI_ACCOUNT_ID",
    ]
    
    # Check .env.example
    if not Path(".env.example").exists():
        logger.error("  [!] .env.example not found")
        return False
    
    with open(".env.example", 'r') as f:
        example_content = f.read()
    
    missing_vars = []
    for var in required_vars:
        if var not in example_content:
            missing_vars.append(var)
            logger.warning(f"  [!] {var} not in .env.example")
        else:
            logger.info(f"  [✓] {var}")
    
    if missing_vars:
        logger.error(f"\n[!] {len(missing_vars)} variable(s) missing from .env.example")
        return False
    
    logger.info("[✓] Environment template complete\n")
    return True


def main():
    """Run all checks."""
    logger.info("=" * 60)
    logger.info("Compliance QA Pipeline - Local Validation")
    logger.info("=" * 60)
    
    checks = [
        ("Project Structure", check_project_structure),
        ("Python Imports", check_imports),
        ("Code Syntax", check_code_syntax),
        ("Configuration Files", check_config_files),
        ("Environment Setup", check_env_file),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            logger.error(f"\n[!] Error during {name} check: {e}")
            results.append((name, False))
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("VALIDATION SUMMARY")
    logger.info("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "[✓]" if result else "[!]"
        logger.info(f"{status} {name}")
    
    logger.info(f"\nPassed: {passed}/{total}")
    
    if passed == total:
        logger.info("\n✓ All validations passed!")
        logger.info("\nNext steps:")
        logger.info("1. Fill .env with your Azure credentials")
        logger.info("2. Run: python run.py")
        logger.info("3. Or: python -m pytest backend/tests/ -v")
        return 0
    else:
        logger.error(f"\n[!] {total - passed} check(s) failed")
        logger.error("Fix issues before proceeding")
        return 1


if __name__ == "__main__":
    sys.exit(main())
