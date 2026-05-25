"""Bug pattern detection using MiMo chain-of-thought reasoning."""
from typing import List
from .base import BaseAnalyzer, Finding

BUG_PROMPT = """Analyze this {language} code for bugs. Focus on:
- Logic errors and off-by-one mistakes
- Null/undefined handling issues
- Resource leaks (unclosed files, connections)
- Race conditions and concurrency bugs
- Type mismatches and implicit coercion errors
- Unhandled exceptions

For each bug found, output JSON:
{{"line": N, "severity": "critical|error|warning", "title": "short title", "description": "explanation", "suggestion": "fix"}}

If no bugs found, return empty array: []

Code ({filepath}):
```{language}
{code}
```

Output JSON array only:"""

class BugDetector(BaseAnalyzer):
    def analyze(self, code: str, language: str, filepath: str) -> List[Finding]:
        if len(code.strip()) < 10:
            return []

        prompt = BUG_PROMPT.format(language=language, code=code[:4000], filepath=filepath)
        response = self.mimo.complete(prompt)

        findings = []
        try:
            import json, re
            match = re.search(r"\[.*\]", response, re.DOTALL)
            if match:
                items = json.loads(match.group())
                for item in items:
                    findings.append(Finding(
                        severity=item.get("severity", "warning"),
                        category="bug",
                        title=item.get("title", "Potential bug"),
                        description=item.get("description", ""),
                        file=filepath,
                        line=item.get("line", 0),
                        suggestion=item.get("suggestion", ""),
                    ))
        except (json.JSONDecodeError, Exception):
            pass

        return findings
