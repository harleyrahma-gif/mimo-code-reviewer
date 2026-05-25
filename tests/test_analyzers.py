"""Unit tests for analyzers."""
import unittest
from unittest.mock import MagicMock
from src.analyzers.security_scanner import SecurityScanner
from src.analyzers.complexity import ComplexityAnalyzer

class MockMiMo:
    def complete(self, prompt):
        return "[]"

class TestSecurityScanner(unittest.TestCase):
    def setUp(self):
        self.scanner = SecurityScanner(MockMiMo())

    def test_detects_sql_injection(self):
        code = '''
def get_user(id):
    query = f"SELECT * FROM users WHERE id = {id}"
    return db.execute(query)
'''
        findings = self.scanner.analyze(code, "python", "test.py")
        self.assertTrue(any("SQL" in f.title or "injection" in f.title.lower() for f in findings))

    def test_detects_eval(self):
        code = "result = eval(user_input)"
        findings = self.scanner.analyze(code, "python", "test.py")
        self.assertTrue(any("eval" in f.title.lower() for f in findings))

    def test_no_false_positive_clean_code(self):
        code = '''
def add(a, b):
    return a + b
'''
        # Pattern scanner should not flag clean code
        findings = [f for f in self.scanner.analyze(code, "python", "test.py") if f.category == "security"]
        self.assertEqual(len(findings), 0)

class TestComplexityAnalyzer(unittest.TestCase):
    def setUp(self):
        self.analyzer = ComplexityAnalyzer(MockMiMo())

    def test_simple_function(self):
        code = "def add(a, b):\n    return a + b"
        findings = self.analyzer.analyze(code, "python", "test.py")
        self.assertEqual(len(findings), 0)

    def test_complex_function(self):
        code = "def complex():\n" + "\n".join([f"    if x{i}: pass" for i in range(15)])
        findings = self.analyzer.analyze(code, "python", "test.py")
        self.assertTrue(len(findings) > 0)

if __name__ == "__main__":
    unittest.main()
