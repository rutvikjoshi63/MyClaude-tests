"""Tests for state schema and reducers."""

from committee.state import (
    CritiqueResult,
    Issue,
    Scores,
    _RESET_SENTINEL,
    critique_reducer,
)


class TestCritiqueReducer:
    def test_append_critiques(self):
        existing = [CritiqueResult(critic_model="a")]
        new = [CritiqueResult(critic_model="b")]
        result = critique_reducer(existing, new)
        assert len(result) == 2
        assert result[0].critic_model == "a"
        assert result[1].critic_model == "b"

    def test_reset_with_sentinel(self):
        existing = [CritiqueResult(critic_model="a"), CritiqueResult(critic_model="b")]
        result = critique_reducer(existing, _RESET_SENTINEL)
        assert result == []

    def test_append_to_empty(self):
        result = critique_reducer([], [CritiqueResult(critic_model="c")])
        assert len(result) == 1

    def test_does_not_mutate_existing(self):
        existing = [CritiqueResult(critic_model="a")]
        original_len = len(existing)
        critique_reducer(existing, [CritiqueResult(critic_model="b")])
        assert len(existing) == original_len

    def test_non_list_input_ignored(self):
        existing = [CritiqueResult(critic_model="a")]
        result = critique_reducer(existing, 42)  # type: ignore
        assert result == existing


class TestDataclassImmutability:
    def test_scores_frozen(self):
        s = Scores(correctness=8.0, completeness=7.0, clarity=9.0, overall=8.0)
        try:
            s.correctness = 5.0  # type: ignore
            assert False, "Should have raised FrozenInstanceError"
        except AttributeError:
            pass

    def test_issue_frozen(self):
        i = Issue(severity="critical", description="test")
        try:
            i.severity = "minor"  # type: ignore
            assert False, "Should have raised FrozenInstanceError"
        except AttributeError:
            pass

    def test_critique_result_frozen(self):
        c = CritiqueResult(critic_model="test")
        try:
            c.critic_model = "other"  # type: ignore
            assert False, "Should have raised FrozenInstanceError"
        except AttributeError:
            pass

    def test_critique_result_defaults(self):
        c = CritiqueResult(critic_model="test")
        assert c.scores == Scores()
        assert c.issues == ()
        assert c.strengths == ()
        assert c.suggestions == ()
        assert c.error is None
