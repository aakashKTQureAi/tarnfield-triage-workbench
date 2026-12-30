"""Verify the manual case workflow when scoring is unavailable."""
from datetime import date

import pytest


@pytest.mark.parametrize("enable_ai", ["0", "1"])
@pytest.mark.parametrize("claims_history", [False, True])
def test_manual_assessment_preserves_local_routing(monkeypatch, enable_ai, claims_history):
    """@main Check manual routing, independent signals and abstention after a failed or disabled assessment."""
    from server import assessment
    from server.facts import facts

    def unavailable_score(case, documents):
        """@helper Simulate scoring with no result and no network requests."""
        return {}

    monkeypatch.setenv("ENABLE_AI", enable_ai)
    monkeypatch.setenv("AI_PROVIDER", "openrouter")
    monkeypatch.setattr(assessment, "score", unavailable_score)
    text = [f"Claims history 5 years issued {date.today()}"] if claims_history else ["Building value $3M"]
    state = {
        "files": [{"role": "Broker", "name": "evidence.xlsx", "facts": facts(text)}],
        "stage": "Under review",
        "contact_info": {"email": "broker@example.test"},
        "total": 3_000_000,
        "level": 0,
    }
    assessment.assess(state)

    assert state["mode"] == "Local checks"
    assert state["confidence"] is None
    assert state["fit"] is None
    assert state["advice"] == "Abstain"
    assert state["review_needed"] is (not claims_history)
    assert any("claims history" in warning for warning in state["warnings"]) is (not claims_history)
