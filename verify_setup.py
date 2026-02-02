#!/usr/bin/env python3
"""
Setup verification script for Endee RAG Document Assistant
Checks all prerequisites and configuration
"""

import sys
import os
from pathlib import Path

def check_python_version():
    """Check Python version >= 3.8"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        return False
    print(f"✓ Python {sys.version.split()[0]}")
    return True

def check_packages():
    """Check required packages"""
    required = [
        "requests",
        "dotenv",
        "streamlit",
        "sentence_transformers",
        "openai",
        "google.generativeai"
    ]
    
    print("\n📦 Checking packages...")
    all_ok = True
    
    for package in required:
        try:
            __import__(package.replace("-", "_"))
            print(f"✓ {package}")
        except ImportError:
            print(f"❌ {package} not installed")
            all_ok = False
    
    if not all_ok:
        print("\nInstall missing packages with:")
        print("  pip install -r requirements.txt")
    
    return all_ok

def check_env_file():
    """Check .env file"""
    print("\n⚙️  Checking configuration...")
    
    env_path = Path(".env")
    
    if not env_path.exists():
        print("❌ .env file not found")
        print("\nCreate .env with:")
        print("  cp .env.example .env")
        print("  # Then edit .env with your API keys")
        return False
    
    print("✓ .env file found")
    
    # Check for required keys
    with open(env_path) as f:
        content = f.read()
    
    if "OPENAI_API_KEY=your_" in content and "GEMINI_API_KEY=your_" in content:
        print("❌ API keys not configured")
        print("Edit .env and set your actual API keys")
        return False
    
    print("✓ Configuration looks good")
    return True

def check_docker():
    """Check Docker is installed"""
    print("\n🐳 Checking Docker...")
    
    import subprocess
    
    try:
        subprocess.run(["docker", "--version"], capture_output=True, check=True)
        print("✓ Docker installed")
        
        # Check if running
        result = subprocess.run(["docker", "ps"], capture_output=True, check=True)
        print("✓ Docker daemon running")
        
        return True
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("❌ Docker not installed or not running")
        print("\nInstall from: https://www.docker.com/products/docker-desktop")
        return False

def check_endee():
    """Check if Endee is running"""
    print("\n🔍 Checking Endee server...")
    
    try:
        import requests
        response = requests.get("http://localhost:8080/health", timeout=5)
        if response.status_code == 200:
            print("✓ Endee server running at http://localhost:8080")
            return True
    except Exception:
        pass
    
    print("❌ Endee server not accessible")
    print("\nStart Endee with:")
    print("  docker-compose up -d")
    return False

def check_documents():
    """Check if documents are present"""
    print("\n📚 Checking documents...")
    
    doc_dir = Path("../data/documents")
    
    if not doc_dir.exists():
        print("❌ Documents directory not found")
        return False
    
    txt_files = list(doc_dir.glob("*.txt"))
    
    if not txt_files:
        print("❌ No documents found")
        print(f"\nAdd .txt files to {doc_dir}")
        return False
    
    print(f"✓ Found {len(txt_files)} document(s)")
    return True

def main():
    """Run all checks"""
    print("=" * 60)
    print("ENDEE RAG DOCUMENT ASSISTANT - SETUP VERIFICATION")
    print("=" * 60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Required Packages", check_packages),
        ("Environment Config", check_env_file),
        ("Docker", check_docker),
        ("Endee Server", check_endee),
        ("Documents", check_documents),
    ]
    
    results = []
    
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"⚠️  Error checking {name}: {str(e)}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    for name, result in results:
        status = "✓" if result else "❌"
        print(f"{status} {name}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n✅ All checks passed! You're ready to go.")
        print("\nNext steps:")
        print("1. Ingest documents: python ingest.py")
        print("2. Start UI:         streamlit run app.py")
        return 0
    else:
        print("\n⚠️  Some checks failed. See above for details.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
