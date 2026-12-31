"""Test scan handling without contacting an inference provider."""
from unittest.mock import Mock

import pytest


@pytest.mark.parametrize("mime,readable,enabled,size,wants_ai", [
    ("image/png", False, True, 100, True),
    ("image/jpeg", False, True, 100, True),
    ("application/pdf", False, True, 100, False),
    ("image/png", True, True, 100, False),
    ("image/png", False, False, 100, False),
    ("image/png", False, True, 2_500_001, False),
])
def test_openrouter_scan_gate(monkeypatch, mime, readable, enabled, size, wants_ai):
    """@main Verify supported scans use vision and every skipped scan keeps its local evidence."""
    from server import vision
    from server.facts import facts

    monkeypatch.setenv("AI_PROVIDER", "openrouter")
    monkeypatch.setenv("OPENROUTER_API_KEY", "fake-key")
    monkeypatch.setenv("ENABLE_AI", "1" if enabled else "0")
    reading = vision.Reading(amount=3250000, source="Page 1", history=False, years=0,
        issued="", fire=False, exception=False, unreadable=False, notes="Schedule",
        confidence=0.9, fit=None, flags=[])
    infer = Mock(return_value=reading)
    monkeypatch.setattr(vision, "infer_openrouter", infer)
    base = facts(["Building insured value: 100000"] if readable else [])
    rules="Verify the requested occupancy against the site schedule."
    result = vision.enrich("test@example.test", mime=mime, content=b"x"*size, lines=[], base=base,
                           guide={"id":14,"rules":rules})
    assert infer.called is wants_ai
    if wants_ai:
        assert rules in infer.call_args.args[1]
        assert infer.call_args.args[2][1]["image_url"]["url"].startswith(f"data:{mime};base64,")
        assert result["values"] == [{"amount": 3250000, "source": "Page 1"}]
        assert result["ai"] and not result["unreadable"]
    else:
        assert result["values"] == base["values"]
        assert bool(result.get("flags")) == (size > 2_500_000)


def test_openrouter_scan_failure_preserves_evidence(monkeypatch):
    """@main Verify an unavailable provider leaves an unreadable scan for manual review."""
    from server import vision
    from server.facts import facts

    for key,value in {"AI_PROVIDER":"openrouter","OPENROUTER_API_KEY":"fake","ENABLE_AI":"1"}.items():
        monkeypatch.setenv(key,value)
    monkeypatch.setattr(vision, "infer_openrouter", Mock(side_effect=TimeoutError))
    result = vision.enrich("test@example.test", b"scan", "image/png", [], facts([]))
    assert result["unreadable"] and result["flags"] == ["Scan needs manual review"]
