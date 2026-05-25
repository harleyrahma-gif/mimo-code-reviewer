"""Cyclomatic complexity analysis."""
import re
from typing import List
from .base import BaseAnalyzer, Finding

# Simple complexity counting per language
COMPLEXITY_PATTERNS = {
    "python": [r"\bif\b", r"\belif\b", r"\bfor\b", r"\bwhile\b", r"\band\b", r"\bor\b", r"\bexcept\b", r"\bwith\b"],
    "javascript": [r"\bif\b", r"\belse\s+if\b", r"\bfor\b", r"\bwhile\b", r"\b\&\&\b", r"\b\|\|\b", r"\bcatch\b", r"\bcase\b", r"\b\?\b"],
    "go": [r"\bif\b", r"\bfor\b", r"\bswitch\b", r"\bcase\b", r"\b\&\&\b", r"\b\|\|\b"],
}

class ComplexityAnalyzer(BaseAnalyzer):
    def analyze(self, code: str, language: str, filepath: str) -> List[Finding]:
        findings = []
        patterns = COMPLEXITY_PATTERNS.get(language, COMPLEXITY_PATTERNS.get("python", []))

        # Split into functions/methods
        if language == "python":
            funcs = re.split(r"^(?=\s*def\s)", code, flags=re.MULTILINE)
        elif language in ("javascript", "typescript"):
            funcs = re.split(r"(?=\s*(?:function|const|let|var)\s+\w+\s*(?:=\s*(?:async\s*)?\(|\())", code, flags=re.MULTILINE)
        else:
            funcs = [code]

        for func_code in funcs:
            if len(func_code.strip()) < 20:
                continue

            complexity = 1
            for pattern in patterns:
                complexity += len(re.findall(pattern, func_code))

            # Extract function name
            name_match = re.search(r"(?:def|function|const|let|var)\s+(\w+)", func_code)
            func_name = name_match.group(1) if name_match else "anonymous"
            line_num = code[:code.find(func_code)].count("\n") + 1

            if complexity > 20:
                findings.append(Finding(
                    severity="error", category="complexity",
                    title=f"Very high complexity: {func_name} ({complexity})",
                    description=f"Cyclomatic complexity of {complexity} exceeds threshold of 20",
                    file=filepath, line=line_num,
                    suggestion="Refactor into smaller functions, extract helper methods",
                ))
            elif complexity > 10:
                findings.append(Finding(
                    severity="warning", category="complexity",
                    title=f"High complexity: {func_name} ({complexity})",
                    description=f"Cyclomatic complexity of {complexity} exceeds recommended threshold of 10",
                    file=filepath, line=line_num,
                    suggestion="Consider simplifying control flow",
                ))

        return findings
