"""LangGraph graph definition for the Committee of LLMs.

Uses the Send API for parallel fan-out to critics and conditional edges
for the evaluate → revise/synthesize decision.

Topology:
    START → plan → [critique(gemini), critique(gpt)] → evaluate
                                                         ↓
                                              revise ← (no consensus)
                                              synthesize ← (consensus) → END
"""

from __future__ import annotations

from langgraph.constants import END, START
from langgraph.types import Send
from langgraph.graph import StateGraph

from committee.config import MODELS
from committee.nodes.critic import critique_node
from committee.nodes.evaluator import evaluate_node
from committee.nodes.planner import plan_node
from committee.nodes.reviser import revise_node
from committee.nodes.synthesizer import synthesize_node
from committee.state import CommitteeState


# ── Fan-out function ────────────────────────────────────────────────────────


def fan_out_to_critics(state: CommitteeState) -> list[Send]:
    """Fan out to both critic models in parallel using Send API."""
    critic_models = [MODELS.critic_gemini_model, MODELS.critic_gpt_model]
    return [
        Send("critique", {**state, "_critic_model": model})
        for model in critic_models
    ]


# ── Routing function ────────────────────────────────────────────────────────


def route_after_evaluation(state: CommitteeState) -> str:
    """Route to revise or synthesize based on consensus."""
    if state.get("consensus_reached", False):
        return "synthesize"
    return "revise"


# ── Graph builder ───────────────────────────────────────────────────────────


def build_graph() -> StateGraph:
    """Build and return the LangGraph state graph."""
    builder = StateGraph(CommitteeState)

    # Nodes
    builder.add_node("plan", plan_node)
    builder.add_node("critique", critique_node)
    builder.add_node("evaluate", evaluate_node)
    builder.add_node("revise", revise_node)
    builder.add_node("synthesize", synthesize_node)

    # START → plan
    builder.add_edge(START, "plan")
    # plan → fan out to critics (parallel via Send)
    builder.add_conditional_edges("plan", fan_out_to_critics, ["critique"])
    # critique → evaluate (fan-in: reducer merges both critiques)
    builder.add_edge("critique", "evaluate")
    # evaluate → revise or synthesize (conditional)
    builder.add_conditional_edges(
        "evaluate",
        route_after_evaluation,
        {"revise": "revise", "synthesize": "synthesize"},
    )
    # revise → fan out to critics again
    builder.add_conditional_edges("revise", fan_out_to_critics, ["critique"])
    # synthesize → END
    builder.add_edge("synthesize", END)

    return builder


def compile_graph():
    """Build and compile the graph, ready for invocation."""
    return build_graph().compile()
