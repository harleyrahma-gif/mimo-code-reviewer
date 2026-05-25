#!/usr/bin/env python3
"""Example: Analyze a repository with MiMo Code Reviewer."""
import sys
sys.path.insert(0, "..")

from src.config import AppConfig
from src.review import cli

if __name__ == "__main__":
    # Analyze current directory
    sys.argv = ["review", "--repo", ".", "--output", "review_output.md"]
    cli()
