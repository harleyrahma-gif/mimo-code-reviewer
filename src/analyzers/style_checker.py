"""Code style and best practices checker."""
from typing import List
from .base import BaseAnalyzer, Finding

STYLE_PROMPT = """Review this {language} code for style and best practices:
- Naming conventions (snake_case, camelCase per language)
- Function/method length (flag if >50 lines)
- Missing docstrings/comments on public APIs
- Dead code and unused imports
- Magic numbers and hardcoded values
- Error handling patterns

For each issue, output JSON:
{{"line": N, "severity": "info|warning", "title": "short title", "description": "explanation", "suggestion": "improvement"}}

Code ({filepath}):
```{language}
{code}
```

Output JSON array only:"""

class StyleChecker(BaseAnalyzer):
    def analyze(self, code: str, language: str, filepath: str) -> List[Finding]:
        if len(code.strip()) < 20:
            return []

        prompt = STYLE_PROMPT.format(language=language, code=code[:4000], filepath=filepath)
        response = self.mimo.complete(prompt)

        findings = []
        try:
            import json, re
            match = re.search(r"\[.*\]", response, re.DOTALL)
            if match:
                items = json.loads(match.group())
                for item in items:
                    findings.append(Finding(
                        severity=item.get("severity", "info"), category="style",
                        title=item.get("title", "Style issue"),
                        description=item.get("description", ""),
                        file=filepath, line=item.get("line", 0),
                        suggestion=item.get("suggestion", ""),
                    ))
        except Exception:
            pass
        return findings
