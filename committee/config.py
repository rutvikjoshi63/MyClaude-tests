"""Configuration loaded from environment variables with sensible defaults."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


def _load_env() -> None:
    """Load .env from the project root (MyClaude-tests/)."""
    project_root = Path(__file__).resolve().parent.parent
    load_dotenv(project_root / ".env")


_load_env()


def _env(key: str, default: str) -> str:
    return os.environ.get(key, default)


def _env_int(key: str, default: int) -> int:
    raw = os.environ.get(key)
    return int(raw) if raw is not None else default


def _env_float(key: str, default: float) -> float:
    raw = os.environ.get(key)
    return float(raw) if raw is not None else default


# ── Model configuration ────────────────────────────────────────────────────


@dataclass(frozen=True)
class ModelConfig:
    """Immutable model configuration."""

    planner_model: str = _env("COMMITTEE_PLANNER_MODEL", "claude-opus-4-6")
    critic_gemini_model: str = _env("COMMITTEE_CRITIC_GEMINI_MODEL", "gemini-3.1-pro")
    critic_gpt_model: str = _env("COMMITTEE_CRITIC_GPT_MODEL", "gpt-5.1")


# ── Threshold configuration ────────────────────────────────────────────────


@dataclass(frozen=True)
class ThresholdConfig:
    """Immutable consensus and iteration thresholds."""

    max_iterations: int = _env_int("COMMITTEE_MAX_ITERATIONS", 3)
    consensus_threshold: float = _env_float("COMMITTEE_CONSENSUS_THRESHOLD", 8.0)
    degraded_threshold: float = _env_float("COMMITTEE_DEGRADED_THRESHOLD", 7.0)


# ── Timeout configuration ──────────────────────────────────────────────────


@dataclass(frozen=True)
class TimeoutConfig:
    """Immutable timeout settings in seconds."""

    planner_timeout: int = _env_int("COMMITTEE_PLANNER_TIMEOUT", 90)
    critic_timeout: int = _env_int("COMMITTEE_CRITIC_TIMEOUT", 60)
    retry_attempts: int = 3
    retry_min_wait: int = 1
    retry_max_wait: int = 4


# ── Wiki paths ──────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class WikiConfig:
    """Paths for wiki integration."""

    wiki_root: Path = Path(__file__).resolve().parent.parent / "wiki"

    @property
    def index_path(self) -> Path:
        return self.wiki_root / "index.md"

    @property
    def log_path(self) -> Path:
        return self.wiki_root / "log.md"

    @property
    def analyses_dir(self) -> Path:
        return self.wiki_root / "analyses"


# ── Top-level singletons ───────────────────────────────────────────────────

MODELS = ModelConfig()
THRESHOLDS = ThresholdConfig()
TIMEOUTS = TimeoutConfig()
WIKI = WikiConfig()
