import json

import httpx
import pytest


@pytest.mark.parametrize("result", ["valid", "rate_limited", "invalid_schema", "truncated"])
def test_openrouter_assessment(monkeypatch, result):
    """@main Verify the text scoring contract and fallback with synthetic provider responses."""
    from server import ai
    from server.analysis import score

    monkeypatch.setenv("AI_PROVIDER", "openrouter")
    monkeypatch.setenv("ENABLE_AI", "1")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("OPENROUTER_MODEL", "google/gemma-4-26b-a4b-it")
    reservations = []
    monkeypatch.setattr(ai, "reserve", reservations.append)
    expected = {"confidence": 0.5, "fit": None,
                "flags": ["missing claims history"], "reasons": ["No report in inventory."]}
    content = {"confidence": "invalid"} if result == "invalid_schema" else expected
    request = httpx.Request("POST", "https://openrouter.ai/api/v1/chat/completions")

    def provider_response(url, **kwargs):
        """@helper Assert the outgoing request and return the selected simulated provider result."""
        assert url == str(request.url)
        assert kwargs["headers"]["Authorization"] == "Bearer test-key"
        payload = kwargs["json"]
        assert payload["model"] == "google/gemma-4-26b-a4b-it"
        assert payload["provider"]["require_parameters"] is True
        response_schema = payload["response_format"]["json_schema"]
        assert response_schema["strict"] is True
        assert set(response_schema["schema"]["required"]) == set(expected)
        assert "The broker may" in payload["messages"][0]["content"]
        if result == "rate_limited":
            return httpx.Response(429, request=request)
        return httpx.Response(200, request=request, json={"choices": [{
            "finish_reason": "length" if result == "truncated" else "stop",
            "message": {"content": json.dumps(content)},
        }]})

    monkeypatch.setattr(ai.httpx, "post", provider_response)
    evidence = [{"actor": "demo-broker", "name": "Schedule.xlsx", "version": 1,
                 "facts": {"notes": "Building value $3M. No claims report."}}]
    assert score({}, evidence) == (expected if result == "valid" else {})
    assert reservations == ["demo-broker"]


@pytest.mark.parametrize("provider,result,expected", [
    ("openrouter", {"confidence": 0.95, "fit": 0.92, "flags": []}, "OpenRouter + checks"),
    ("openai", {"confidence": 0.95, "fit": 0.92, "flags": []}, "OpenAI + checks"),
    ("openrouter", {}, "Local checks"),
])
def test_assessment_provider_label(monkeypatch, provider, result, expected):
    """@main Verify the staff label for a successful provider result or a local fallback."""
    from datetime import date
    from server import assessment
    from server.facts import facts

    def fake_score(case, documents):
        """@helper Return the configured model result for the synthetic case."""
        return result

    monkeypatch.setenv("AI_PROVIDER", provider)
    monkeypatch.setattr(assessment, "score", fake_score)
    evidence = facts([f"Claims history 5 years issued {date.today()}"])
    state = {"files": [{"role": "Broker", "name": "loss.xlsx", "facts": evidence}],
             "stage": "Under review", "contact_info": {"email": "broker@example.test"},
             "total": 1000000, "level": 0}
    assessment.assess(state)
    assert state["mode"] == expected
    if not result:
        assert state["fit"] is None and state["advice"] == "Abstain"
