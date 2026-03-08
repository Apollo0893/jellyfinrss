#!/usr/bin/env python3
"""
Validation script for Docker setup.
Checks that all required files exist and are properly configured.
"""

import os
import sys
from pathlib import Path


def check_file_exists(filepath, description):
    """Check if a file exists and report result."""
    if os.path.exists(filepath):
        print(f"✓ {description}: {filepath}")
        return True
    else:
        print(f"✗ {description}: {filepath} NOT FOUND")
        return False


def check_dockerfile():
    """Validate Dockerfile contents."""
    if not os.path.exists("Dockerfile"):
        return False
    
    with open("Dockerfile", "r") as f:
        content = f.read()
    
    checks = [
        ("python:3.11-slim" in content, "Uses python:3.11-slim base image"),
        ("EXPOSE 5086" in content, "Exposes port 5086"),
        ("WORKDIR /app" in content, "Sets working directory to /app"),
        ("requirements.txt" in content, "Installs requirements"),
        ("COPY src/" in content, "Copies source code"),
        ('CMD ["python", "-m", "src.main"]' in content, "Sets correct CMD"),
    ]
    
    all_passed = True
    for passed, description in checks:
        if passed:
            print(f"  ✓ {description}")
        else:
            print(f"  ✗ {description}")
            all_passed = False
    
    return all_passed


def check_docker_compose():
    """Validate docker-compose.yml contents."""
    if not os.path.exists("docker-compose.yml"):
        return False
    
    with open("docker-compose.yml", "r") as f:
        content = f.read()
    
    checks = [
        ("jellyfin-rss-feed:" in content, "Service name defined"),
        ("5086:5086" in content, "Port mapping configured"),
        ("JELLYFIN_API_KEY" in content, "JELLYFIN_API_KEY variable defined"),
        ("JELLYFIN_URL" in content, "JELLYFIN_URL variable defined"),
        ("FEED_DAYS" in content, "FEED_DAYS variable defined"),
        ("FEED_LIMIT" in content, "FEED_LIMIT variable defined"),
        ("unless-stopped" in content, "Restart policy configured"),
    ]
    
    all_passed = True
    for passed, description in checks:
        if passed:
            print(f"  ✓ {description}")
        else:
            print(f"  ✗ {description}")
            all_passed = False
    
    return all_passed


def check_source_files():
    """Check that all required source files exist."""
    required_files = [
        "src/__init__.py",
        "src/main.py",
        "src/config.py",
        "src/logger.py",
        "src/jellyfin_client.py",
        "src/rss_builder.py",
        "src/app.py",
    ]
    
    all_exist = True
    for filepath in required_files:
        if os.path.exists(filepath):
            print(f"  ✓ {filepath}")
        else:
            print(f"  ✗ {filepath} NOT FOUND")
            all_exist = False
    
    return all_exist


def main():
    """Run all validation checks."""
    print("=" * 60)
    print("Docker Setup Validation")
    print("=" * 60)
    print()
    
    all_passed = True
    
    # Check core Docker files
    print("Checking Docker files...")
    all_passed &= check_file_exists("Dockerfile", "Dockerfile")
    all_passed &= check_file_exists("docker-compose.yml", "docker-compose.yml")
    all_passed &= check_file_exists(".dockerignore", ".dockerignore")
    all_passed &= check_file_exists("requirements.txt", "requirements.txt")
    print()
    
    # Validate Dockerfile contents
    print("Validating Dockerfile contents...")
    all_passed &= check_dockerfile()
    print()
    
    # Validate docker-compose.yml contents
    print("Validating docker-compose.yml contents...")
    all_passed &= check_docker_compose()
    print()
    
    # Check source files
    print("Checking source files...")
    all_passed &= check_source_files()
    print()
    
    # Check documentation
    print("Checking documentation...")
    all_passed &= check_file_exists("README.md", "README.md")
    all_passed &= check_file_exists("DOCKER_TEST_VALIDATION.md", "Docker test validation guide")
    print()
    
    # Final result
    print("=" * 60)
    if all_passed:
        print("✓ All validation checks passed!")
        print()
        print("Next steps:")
        print("1. Build Docker image: docker build -t jellyfin-rss-feed:test .")
        print("2. Follow testing procedures in DOCKER_TEST_VALIDATION.md")
        return 0
    else:
        print("✗ Some validation checks failed!")
        print("Please fix the issues above before building the Docker image.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
