"""Base analyzer interface."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List

@dataclass
class Finding:
    severity: str  # info, warning, error, critical
    category: str  # bug, security, style, complexity
    title: str
    description: str
    file: str
    line: int = 0
    suggestion: str = ""
    cwe: str = ""
    owasp: str = ""

class BaseAnalyzer(ABC):
    def __init__(self, mimo_client):
        self.mimo = mimo_client

    @abstractmethod
    def analyze(self, code: str, language: str, filepath: str) -> List[Finding]:
        pass
