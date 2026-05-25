# MiMo Code Reviewer

AI-powered code review tool using Xiaomi MiMo reasoning model. Analyzes pull requests, detects bugs, security vulnerabilities, and suggests improvements with deep chain-of-thought reasoning.

## Features

- **Deep Reasoning Analysis** — MiMo's chain-of-thought catches subtle bugs that pattern-matching tools miss
- **Security Scanning** — Detects OWASP Top 10, hardcoded secrets, injection vectors
- **Multi-Language** — Python, JavaScript/TypeScript, Go, Rust, Solidity
- **GitHub Integration** — Posts review comments directly on PRs
- **Batch Mode** — Review entire repositories in one run
- **Cost Tracking** — Real-time token usage and cost monitoring

## Quick Start

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your OpenRouter API key

# Review a single file
python -m src.review --file path/to/code.py

# Review a GitHub PR
python -m src.review --pr owner/repo#123

# Review entire repo
python -m src.review --repo ./my-project --output report.md
```

## Architecture

```
src/
├── review.py              # CLI entry point
├── config.py              # Configuration management
├── analyzers/
│   ├── bug_detector.py    # Bug pattern detection via MiMo reasoning
│   ├── security_scanner.py # OWASP/security vulnerability scanning
│   ├── style_checker.py   # Code style and best practices
│   └── complexity.py      # Cyclomatic complexity analysis
├── reporters/
│   ├── markdown.py        # Markdown report generation
│   ├── github_pr.py       # GitHub PR comment posting
│   └── json_report.py     # Machine-readable JSON output
└── utils/
    ├── code_parser.py     # AST parsing for multiple languages
    ├── token_tracker.py   # Token usage and cost tracking
    └── mimo_client.py     # Xiaomi MiMo API client via OpenRouter
```

## MiMo Reasoning Example

```
[INPUT] def get_user(id):
           query = f"SELECT * FROM users WHERE id = {id}"
           return db.execute(query)

[MiMo REASONING]
Let me analyze this function step by step:
1. The function takes an `id` parameter and directly interpolates it into SQL
2. No input validation or sanitization on the `id` parameter
3. If `id` comes from user input, an attacker could inject SQL
4. This is a classic SQL injection vulnerability (CWE-89)

[OUTPUT] 🔴 CRITICAL: SQL Injection in get_user()
         Line 2: f-string interpolation in SQL query
         Fix: Use parameterized queries
         Severity: Critical | CWE-89 | OWASP A03:2021
```

## Cost Estimate

| Scope          | Files | Tokens  | Cost   | Time  |
|----------------|-------|---------|--------|-------|
| Single file    | 1     | ~2,000  | ~$0.002| 5s    |
| Small PR       | 5-10  | ~15,000 | ~$0.01 | 30s   |
| Full repo      | 50+   | ~100,000| ~$0.08 | 5min  |

## License

MIT
