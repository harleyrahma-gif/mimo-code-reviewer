"""CLI entry point for MiMo Code Reviewer."""
import click
import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from src.config import AppConfig
from src.analyzers.bug_detector import BugDetector
from src.analyzers.security_scanner import SecurityScanner
from src.analyzers.style_checker import StyleChecker
from src.analyzers.complexity import ComplexityAnalyzer
from src.reporters.markdown import MarkdownReporter
from src.reporters.json_report import JsonReporter
from src.utils.code_parser import CodeParser
from src.utils.token_tracker import TokenTracker
from src.utils.mimo_client import MiMoClient

console = Console()

@click.group()
@click.option("--env", default=".env", help="Path to .env file")
@click.pass_context
def cli(ctx, env):
    ctx.ensure_object(dict)
    ctx.obj["config"] = AppConfig.from_env(env)
    console.print(Panel("[bold cyan]MiMo Code Reviewer v1.0[/]", subtitle="Powered by Xiaomi MiMo"))

@cli.command()
@click.option("--file", "-f", type=click.Path(exists=True), help="Single file to review")
@click.option("--repo", "-r", type=click.Path(exists=True), help="Repository directory to review")
@click.option("--pr", help="GitHub PR to review (owner/repo#123)")
@click.option("--output", "-o", help="Output file path")
@click.option("--format", "fmt", type=click.Choice(["markdown", "json"]), default="markdown")
@click.pass_context
def run(ctx, file, repo, pr, output, fmt):
    config = ctx.obj["config"]
    tracker = TokenTracker()
    mimo = MiMoClient(config.mimo, tracker)

    analyzers = [
        BugDetector(mimo),
        SecurityScanner(mimo),
        StyleChecker(mimo),
        ComplexityAnalyzer(mimo),
    ]

    parser = CodeParser(config.review.languages)
    files = []

    if file:
        files = [Path(file)]
    elif repo:
        files = parser.scan_directory(Path(repo), config.review.skip_patterns, config.review.max_file_size_kb)
    elif pr:
        console.print(f"[yellow]PR review not yet implemented: {pr}[/]")
        return
    else:
        console.print("[red]Specify --file, --repo, or --pr[/]")
        sys.exit(1)

    console.print(f"[green]Found {len(files)} files to review[/]")

    results = []
    with Progress(SpinnerColumn(), TextColumn("{task.description}"), console=console) as progress:
        for f in files:
            task = progress.add_task(f"Reviewing {f.name}...", total=None)
            code = f.read_text(errors="ignore")
            lang = parser.detect_language(f)

            findings = []
            for analyzer in analyzers:
                findings.extend(analyzer.analyze(code, lang, str(f)))

            results.append({"file": str(f), "language": lang, "findings": findings})
            progress.update(task, description=f"[green]✓[/] {f.name}")

    reporter = JsonReporter() if fmt == "json" else MarkdownReporter()
    report = reporter.generate(results, tracker.get_stats())

    if output:
        Path(output).write_text(report)
        console.print(f"[green]Report saved to {output}[/]")
    else:
        console.print(report)

    console.print(f"\n[dim]Tokens: {tracker.total_tokens} | Cost: ${tracker.total_cost:.4f}[/]')

if __name__ == "__main__":
    cli()
