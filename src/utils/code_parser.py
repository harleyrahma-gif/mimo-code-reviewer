"""Multi-language code file parser."""
from pathlib import Path
from typing import List

LANGUAGE_MAP = {
    ".py": "python", ".pyw": "python",
    ".js": "javascript", ".mjs": "javascript", ".cjs": "javascript",
    ".ts": "typescript", ".tsx": "typescript",
    ".go": "go",
    ".rs": "rust",
    ".sol": "solidity",
    ".jsx": "javascript",
}

class CodeParser:
    def __init__(self, supported_languages: list):
        self.supported = supported_languages

    def detect_language(self, filepath: Path) -> str:
        suffix = filepath.suffix.lower()
        return LANGUAGE_MAP.get(suffix, "unknown")

    def scan_directory(self, directory: Path, skip_patterns: list, max_size_kb: int) -> List[Path]:
        files = []
        for ext in LANGUAGE_MAP:
            for f in directory.rglob(f"*{ext}"):
                # Skip patterns
                if any(p in str(f) for p in skip_patterns):
                    continue
                # Size check
                if f.stat().st_size > max_size_kb * 1024:
                    continue
                # Language check
                lang = self.detect_language(f)
                if lang in self.supported or "unknown" not in self.supported:
                    files.append(f)
        return sorted(files)

    def extract_functions(self, code: str, language: str) -> list:
        """Extract function definitions with line numbers."""
        import re
        patterns = {
            "python": r"^\s*(?:async\s+)?def\s+(\w+)",
            "javascript": r"(?:function\s+(\w+)|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?\()",
            "typescript": r"(?:function\s+(\w+)|(?:const|let|var)\s+(\w+).*[=:]\s*(?:async\s*)?\()",
            "go": r"^\s*func\s+(?:\(\w+\s+\*?\w+\)\s+)?(\w+)",
            "solidity": r"function\s+(\w+)",
        }
        pattern = patterns.get(language, patterns["python"])
        matches = []
        for i, line in enumerate(code.split("\n"), 1):
            m = re.search(pattern, line)
            if m:
                name = m.group(1) or m.group(2)
                matches.append({"name": name, "line": i})
        return matches
