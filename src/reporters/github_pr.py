"""GitHub PR review comment poster."""
import httpx

class GitHubPRReporter:
    def __init__(self, token: str):
        self.token = token
        self.base = "https://api.github.com"
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json",
        }

    def post_review(self, owner: str, repo: str, pr_number: int, findings: list) -> dict:
        body = self._format_review_body(findings)
        url = f"{self.base}/repos/{owner}/{repo}/pulls/{pr_number}/reviews"
        payload = {"body": body, "event": "COMMENT"}

        with httpx.Client() as client:
            resp = client.post(url, json=payload, headers=self.headers, timeout=30)
            return {"status": resp.status_code, "data": resp.json() if resp.status_code < 500 else {}}

    def _format_review_body(self, findings: list) -> str:
        if not findings:
            return "## MiMo Code Review\n\n✅ No issues found!"

        lines = ["## MiMo Code Review\n"]
        severity_order = {"critical": 0, "error": 1, "high": 2, "medium": 3, "warning": 4, "low": 5, "info": 6}
        sorted_findings = sorted(findings, key=lambda f: severity_order.get(f.severity, 99))

        for f in sorted_findings:
            icon = {"critical": "🔴", "error": "🟠", "high": "🟠", "medium": "🟡", "warning": "🟡", "low": "🟢", "info": "🔵"}.get(f.severity, "⚪")
            lines.append(f"### {icon} {f.title}")
            if f.line:
                lines.append(f"**Line {f.line}** | {f.category}")
            lines.append(f"{f.description}")
            if f.suggestion:
                lines.append(f"**Fix:** {f.suggestion}")
            if f.cwe:
                lines.append(f"*{f.cwe} | {f.owasp}*")
            lines.append("")

        return "\n".join(lines)

    def list_prs(self, owner: str, repo: str) -> list:
        url = f"{self.base}/repos/{owner}/{repo}/pulls?state=open"
        with httpx.Client() as client:
            resp = client.get(url, headers=self.headers, timeout=30)
            return resp.json() if resp.status_code == 200 else []
