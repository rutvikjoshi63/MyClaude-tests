"""CLI entry point — Click + Rich for the Committee of LLMs."""

from __future__ import annotations

from pathlib import Path

import click
from rich.console import Console
from rich.live import Live
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table

from committee.graph import compile_graph
from committee.state import CommitteeState, CritiqueResult
from committee.wiki.reader import find_cross_refs
from committee.wiki.writer import write_analysis

console = Console()


def _render_status(phase: str, iteration: int, critiques: list[CritiqueResult]) -> Table:
    """Build a Rich table showing current deliberation status."""
    table = Table(title=f"Committee Deliberation — {phase}", show_header=True)
    table.add_column("Model", style="cyan")
    table.add_column("Overall", justify="center")
    table.add_column("Issues", justify="center")
    table.add_column("Status", style="bold")

    for c in critiques:
        if c.error:
            table.add_row(c.critic_model, "—", "—", f"[red]ERROR: {c.error[:40]}[/red]")
        else:
            issue_count = len(c.issues)
            critical = sum(1 for i in c.issues if i.severity == "critical")
            score_color = "green" if c.scores.overall >= 8 else "yellow" if c.scores.overall >= 6 else "red"
            table.add_row(
                c.critic_model,
                f"[{score_color}]{c.scores.overall:.1f}/10[/{score_color}]",
                f"{issue_count} ({critical} critical)" if critical else str(issue_count),
                "[green]OK[/green]" if c.scores.overall >= 8 else "[yellow]Needs work[/yellow]",
            )
    return table


@click.command()
@click.argument("prompt")
@click.option(
    "--task-type",
    type=click.Choice(["code-review", "architecture-plan", "implementation-plan"]),
    default="code-review",
    help="Type of task to deliberate on.",
)
@click.option(
    "--context-file",
    multiple=True,
    type=click.Path(exists=True),
    help="File(s) to include as context. Can be repeated.",
)
@click.option("--dry-run", is_flag=True, help="Run deliberation but don't write wiki files.")
@click.option("--verbose", is_flag=True, help="Show detailed progress.")
def main(
    prompt: str,
    task_type: str,
    context_file: tuple[str, ...],
    dry_run: bool,
    verbose: bool,
) -> None:
    """Run a Committee of LLMs deliberation on PROMPT."""
    console.print(Panel(f"[bold]Committee of LLMs[/bold]\n{prompt}", style="blue"))

    # Read context files
    context_files: list[str] = []
    for path_str in context_file:
        path = Path(path_str)
        try:
            context_files.append(path.read_text(encoding="utf-8"))
        except Exception as exc:
            console.print(f"[yellow]Warning: Could not read {path}: {exc}[/yellow]")

    # Find cross-references
    cross_refs = find_cross_refs(prompt)
    if cross_refs and verbose:
        console.print(f"[dim]Found {len(cross_refs)} related wiki pages: {', '.join(cross_refs)}[/dim]")

    # Build initial state
    initial_state: CommitteeState = {
        "user_prompt": prompt,
        "task_type": task_type,
        "context_files": context_files,
        "wiki_cross_refs": cross_refs,
        "current_plan": "",
        "current_iteration": 0,
        "pending_critiques": [],
        "revision_history": [],
        "consensus_reached": False,
        "consensus_reason": "",
        "final_output": "",
        "wiki_filename": "",
        "errors": [],
    }

    # Compile and run graph
    graph = compile_graph()

    if verbose:
        console.print("[dim]Running deliberation graph...[/dim]")

    final_state = graph.invoke(initial_state)

    # Display results
    console.print()

    # Show critique summary
    if final_state.get("revision_history"):
        for rev in final_state["revision_history"]:
            table = _render_status(
                f"Iteration {rev.iteration}",
                rev.iteration,
                list(rev.critiques),
            )
            console.print(table)
            console.print()

    # Consensus result
    consensus = final_state.get("consensus_reason", "unknown")
    console.print(Panel(f"[bold]Consensus:[/bold] {consensus}", style="green"))

    # Write wiki output
    if final_state.get("final_output"):
        if dry_run:
            console.print("[yellow]Dry run — no files written.[/yellow]")
            console.print()
            console.print(Markdown(final_state["final_output"]))
        else:
            path = write_analysis(final_state, dry_run=dry_run)
            console.print(f"[green]Analysis written to:[/green] {path}")

    # Errors
    if final_state.get("errors"):
        console.print()
        for err in final_state["errors"]:
            console.print(f"[red]Error:[/red] {err}")
