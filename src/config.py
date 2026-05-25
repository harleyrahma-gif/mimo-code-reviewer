"""Configuration management for MiMo Code Reviewer."""
import os
from dataclasses import dataclass, field
from pathlib import Path
from dotenv import load_dotenv

@dataclass
class MiMoConfig:
    api_key: str = ""
    model: str = "xiaomi/mimo-7b"
    temperature: float = 0.3
    max_tokens: int = 4096
    base_url: str = "https://openrouter.ai/api/v1"

@dataclass
class ReviewConfig:
    languages: list = field(default_factory=lambda: ["python", "javascript", "typescript", "go", "solidity"])
    severity_threshold: str = "info"  # info, warning, error, critical
    max_file_size_kb: int = 500
    skip_patterns: list = field(default_factory=lambda: ["test_", "_test.py", ".min.js", "vendor/"])
    output_format: str = "markdown"

@dataclass
class AppConfig:
    mimo: MiMoConfig = field(default_factory=MiMoConfig)
    review: ReviewConfig = field(default_factory=ReviewConfig)
    github_token: str = ""

    @classmethod
    def from_env(cls, env_path: str = ".env") -> "AppConfig":
        load_dotenv(env_path)
        return cls(
            mimo=MiMoConfig(
                api_key=os.getenv("OPENROUTER_API_KEY", ""),
                model=os.getenv("MIMO_MODEL", "xiaomi/mimo-7b"),
                temperature=float(os.getenv("MIMO_TEMPERATURE", "0.3")),
                max_tokens=int(os.getenv("MIMO_MAX_TOKENS", "4096")),
            ),
            github_token=os.getenv("GITHUB_TOKEN", ""),
            review=ReviewConfig(
                output_format=os.getenv("DEFAULT_OUTPUT_FORMAT", "markdown"),
            ),
        )
