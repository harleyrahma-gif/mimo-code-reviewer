#!/usr/bin/env python3
"""Example: Batch analyze multiple repositories."""
import subprocess
import json
from pathlib import Path

repos = [
    "./my-project-1",
    "./my-project-2",
    "./my-project-3",
]

results = []
for repo in repos:
    if not Path(repo).exists():
        print(f"Skipping {repo} (not found)")
        continue

    print(f"\nAnalyzing {repo}...")
    output = f"reports/{Path(repo).name}_review.json"

    result = subprocess.run(
        ["python", "-m", "src.review", "--repo", repo, "--format", "json", "--output", output],
        capture_output=True, text=True
    )

    if result.returncode == 0:
        with open(output) as f:
            data = json.load(f)
        results.append({
            "repo": repo,
            "files": data["summary"]["files_reviewed"],
            "findings": data["summary"]["total_findings"],
        })
        print(f"  ✓ {data['summary']['total_findings']} findings in {data['summary']['files_reviewed']} files")
    else:
        print(f"  ✗ Error: {result.stderr[:100]}")

print("\n=== Batch Summary ===")
for r in results:
    print(f"  {r['repo']}: {r['findings']} findings in {r['files']} files")
