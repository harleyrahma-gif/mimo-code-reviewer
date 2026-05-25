"""Security vulnerability scanning using MiMo reasoning."""
import re
from typing import List
from .base import BaseAnalyzer, Finding

SECURITY_PATTERNS = {
    "python": [
        (r"eval\s*\(", "Use of eval()", "critical", "CWE-95", "A03:2021"),
        (r"exec\s*\(", "Use of exec()", "critical", "CWE-95", "A03:2021"),
        (r"f['"].*\{.*\}.*['"].*(?:SELECT|INSERT|UPDATE|DELETE)", "SQL injection via f-string", "critical", "CWE-89", "A03:2021"),
        (r"\.(?:format|join)\s*\(.*(?:SELECT|INSERT|UPDATE|DELETE)", "SQL injection via format", "critical", "CWE-89", "A03:2021"),
        (r"pickle\.load", "Unsafe deserialization", "high", "CWE-502", "A08:2021"),
        (r"subprocess\.(?:call|run|Popen).*shell\s*=\s*True", "Shell injection risk", "high", "CWE-78", "A03:2021"),
        (r"os\.system\s*\(", "Command injection via os.system", "high", "CWE-78", "A03:2021"),
        (r"password\s*=\s*['"]", "Hardcoded password", "high", "CWE-798", "A07:2021"),
        (r"(?:api[_-]?key|secret|token)\s*=\s*['"][a-zA-Z0-9]", "Hardcoded secret", "high", "CWE-798", "A07:2021"),
    ],
    "javascript": [
        (r"eval\s*\(", "Use of eval()", "critical", "CWE-95", "A03:2021"),
        (r"innerHTML\s*=", "XSS via innerHTML", "high", "CWE-79", "A03:2021"),
        (r"document\.write\s*\(", "XSS via document.write", "high", "CWE-79", "A03:2021"),
        (r"dangerouslySetInnerHTML", "XSS via dangerouslySetInnerHTML", "medium", "CWE-79", "A03:2021"),
        (r"(?:password|secret|api[_-]?key)\s*[:=]\s*['"]", "Hardcoded secret", "high", "CWE-798", "A07:2021"),
        (r"new Function\s*\(", "Code injection via Function constructor", "high", "CWE-95", "A03:2021"),
    ],
    "solidity": [
        (r"tx\.origin", "Use of tx.origin for auth", "critical", "CWE-477", "A04:2021"),
        (r"suicide\s*\(|selfdestruct\s*\(", "Contract selfdestruct", "high", "CWE-477", "A04:2021"),
        (r"call\.value", "Unchecked call value", "high", "CWE-252", "A04:2021"),
        (r"block\.timestamp", "Timestamp dependence", "medium", "CWE-829", "A04:2021"),
        (r"(?:reentrancy|reentrant)", "Potential reentrancy", "critical", "CWE-362", "A04:2021"),
    ],
}

SEC_PROMPT = """Perform a security audit on this {language} code. Check for:
- OWASP Top 10 vulnerabilities
- Hardcoded credentials and secrets
- Injection vulnerabilities (SQL, XSS, command, code)
- Unsafe deserialization and memory operations
- Access control and authorization issues

For each finding, output JSON:
{{"line": N, "severity": "critical|high|medium|low", "title": "short title", "description": "explanation", "cwe": "CWE-XXX", "owasp": "AXX:2021", "suggestion": "fix"}}

Code ({filepath}):
```{language}
{code}
```

Output JSON array only:"""

class SecurityScanner(BaseAnalyzer):
    def analyze(self, code: str, language: str, filepath: str) -> List[Finding]:
        findings = []

        # Pattern-based detection
        patterns = SECURITY_PATTERNS.get(language, [])
        for pattern, title, severity, cwe, owasp in patterns:
            for match in re.finditer(pattern, code, re.IGNORECASE):
                line_num = code[:match.start()].count("\n") + 1
                findings.append(Finding(
                    severity=severity, category="security", title=title,
                    description=f"Pattern match: {match.group()[:80]}",
                    file=filepath, line=line_num, cwe=cwe, owasp=owasp,
                    suggestion=f"Review and fix {title.lower()}"
                ))

        # MiMo deep analysis for complex vulnerabilities
        if len(code.strip()) > 50:
            prompt = SEC_PROMPT.format(language=language, code=code[:4000], filepath=filepath)
            response = self.mimo.complete(prompt)
            try:
                import json as _json
                match = re.search(r"\[.*\]", response, re.DOTALL)
                if match:
                    items = _json.loads(match.group())
                    for item in items:
                        findings.append(Finding(
                            severity=item.get("severity", "medium"), category="security",
                            title=item.get("title", "Security issue"),
                            description=item.get("description", ""),
                            file=filepath, line=item.get("line", 0),
                            cwe=item.get("cwe", ""), owasp=item.get("owasp", ""),
                            suggestion=item.get("suggestion", ""),
                        ))
            except Exception:
                pass

        # Deduplicate
        seen = set()
        unique = []
        for f in findings:
            key = (f.file, f.line, f.title)
            if key not in seen:
                seen.add(key)
                unique.append(f)

        return unique
