"""Markdown report generator."""
from datetime import datetime

SEVERITY_ICONS = {"critical": "🔴", "error": "🟠", "warning": "🟡", "info": "🔵", "low": "🟢", "medium": "🟡", "high": "🟠"}

class MarkdownReporter:
    def generate(self, results: list, stats: dict) -> str:
        lines = [
            "# MiMo Code Review Report",
            f"\n*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*",
            f"*Model: Xiaomi MiMo via OpenRouter*\n",
        ]

        # Summary
        total_findings = sum(len(r["findings"]) for r in results)
        by_severity = {}
        for r in results:
            for f in r["findings"]:
                by_severity[f.severity] = by_severity.get(f.severity, 0) + 1

        lines.append("## Summary\n")
        lines.append(f"| Metric | Value |")
        lines.append(f"|--------|-------|")
        lines.append(f"| Files Reviewed | {len(results)} |")
        lines.append(f"| Total Findings | {total_findings} |")
        for sev in ["critical", "error", "high", "medium", "warning", "low", "info"]:
            if sev in by_severity:
                icon = SEVERITY_ICONS.get(sev, "⚪")
                lines.append(f"| {icon} {sev.title()} | {by_severity[sev]} |")
        if stats:
            lines.append(f"| Tokens Used | {stats.get('total_tokens', 'N/A')} |")
            lines.append(f"| Estimated Cost | ${stats.get('total_cost', 0):.4f} |")
        lines.append("")

        # Findings by file
        for r in results:
            if not r["findings"]:
                continue
            lines.append(f"## 📄 `{r['file']}` ({r['language']})\n")
            for f in sorted(r["findings"], key=lambda x: ["critical","error","high","medium","warning","info","low"].index(x.severity) if x.severity in ["critical","error","high","medium","warning","info","low"] else 99):
                icon = SEVERITY_ICONS.get(f.severity, "⚪")
                lines.append(f"### {icon} {f.title}\n")
                lines.append(f"- **Severity:** {f.severity}")
                if f.line:
                    lines.append(f"- **Line:** {f.line}")
                lines.append(f"- **Category:** {f.category}")
                if f.cwe:
                    lines.append(f"- **CWE:** {f.cwe}")
                if f.owasp:
                    lines.append(f"- **OWASP:** {f.owasp}")
                lines.append(f"- **Description:** {f.description}")
                if f.suggestion:
                    lines.append(f"- **Fix:** {f.suggestion}")
                lines.append("")

        if total_findings == 0:
            lines.append("## ✅ No issues found!\n")

        lines.append("---\n*Powered by MiMo Code Reviewer — Xiaomi MiMo reasoning*")
        return "\n".join(lines)
