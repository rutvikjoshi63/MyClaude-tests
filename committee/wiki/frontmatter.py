"""YAML frontmatter generation for wiki analysis pages."""

from __future__ import annotations

from datetime import date

import yaml


def generate_frontmatter(
    *,
    title: str,
    task_type: str,
    tags: list[str],
    model_planner: str,
    model_critics: list[str],
    iterations: int,
    consensus_score: float,
) -> str:
    """Generate YAML frontmatter string for a wiki analysis page."""
    today = date.today().isoformat()
    data = {
        "title": title,
        "type": "analysis",
        "analysis_type": "synthesis",
        "subjects": [],
        "created": today,
        "updated": today,
        "tags": sorted(set(["committee-analysis", task_type, *tags])),
        "deliberation": {
            "model_planner": model_planner,
            "model_critics": model_critics,
            "iterations": iterations,
            "consensus_score": round(consensus_score, 1),
        },
    }
    dumped = yaml.dump(data, default_flow_style=False, sort_keys=False, allow_unicode=True)
    return f"---\n{dumped}---\n"
