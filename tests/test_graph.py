"""Tests for graph topology and routing."""

from unittest.mock import MagicMock, patch

from committee.graph import (
    build_graph,
    fan_out_to_critics,
    route_after_evaluation,
)
from committee.state import CommitteeState


def _minimal_state(**overrides) -> CommitteeState:
    base: CommitteeState = {
        "user_prompt": "test",
        "task_type": "code-review",
        "context_files": [],
        "wiki_cross_refs": [],
        "current_plan": "some plan",
        "current_iteration": 1,
        "pending_critiques": [],
        "revision_history": [],
        "consensus_reached": False,
        "consensus_reason": "",
        "final_output": "",
        "wiki_filename": "",
        "errors": [],
    }
    return {**base, **overrides}


class TestFanOutToCritics:
    def test_returns_two_send_objects(self):
        state = _minimal_state()
        sends = fan_out_to_critics(state)
        assert len(sends) == 2

    def test_send_targets_critique_node(self):
        state = _minimal_state()
        sends = fan_out_to_critics(state)
        for s in sends:
            assert s.node == "critique"

    def test_send_includes_critic_model(self):
        state = _minimal_state()
        sends = fan_out_to_critics(state)
        models = {s.arg["_critic_model"] for s in sends}
        assert "gemini-3.1-pro" in models
        assert "gpt-5.1" in models

    def test_send_preserves_state(self):
        state = _minimal_state(user_prompt="special prompt")
        sends = fan_out_to_critics(state)
        for s in sends:
            assert s.arg["user_prompt"] == "special prompt"


class TestRouteAfterEvaluation:
    def test_routes_to_synthesize_on_consensus(self):
        state = _minimal_state(consensus_reached=True)
        assert route_after_evaluation(state) == "synthesize"

    def test_routes_to_revise_without_consensus(self):
        state = _minimal_state(consensus_reached=False)
        assert route_after_evaluation(state) == "revise"

    def test_defaults_to_revise_when_missing(self):
        state = _minimal_state()
        # consensus_reached defaults to False
        assert route_after_evaluation(state) == "revise"


class TestGraphTopology:
    def test_graph_builds_without_error(self):
        graph = build_graph()
        assert graph is not None

    def test_graph_has_all_nodes(self):
        graph = build_graph()
        node_names = set(graph.nodes.keys())
        expected = {"plan", "critique", "evaluate", "revise", "synthesize"}
        assert expected.issubset(node_names)

    def test_graph_compiles(self):
        graph = build_graph()
        compiled = graph.compile()
        assert compiled is not None
