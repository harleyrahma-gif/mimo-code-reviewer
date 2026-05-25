"""JSON report generator."""
import json
from datetime import datetime

class JsonReporter:
    def generate(self, results: list, stats: dict) -> str:
        report = {
            "generated": datetime.now().isoformat(),
            "model": "xiaomi/mimo-7b",
            "stats": stats,
            "summary": {
                "files_reviewed": len(results),
                "total_findings": sum(len(r["findings"]) for r in results),
            },
            "files": [],
        }

        for r in results:
            file_entry = {
                "path": r["file"],
                "language": r["language"],
                "findings": [
                    {
                        "severity": f.severity, "category": f.category,
                        "title": f.title, "description": f.description,
                        "line": f.line, "suggestion": f.suggestion,
                        "cwe": f.cwe, "owasp": f.owasp,
                    }
                    for f in r["findings"]
                ],
            }
            report["files"].append(file_entry)

        return json.dumps(report, indent=2)
