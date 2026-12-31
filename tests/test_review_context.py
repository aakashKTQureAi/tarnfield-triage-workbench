"""Exercise hosted reviewer regressions without calling a provider or using live cases."""
from datetime import date, timedelta
from unittest.mock import patch
import pytest
from server import analysis, staff_drafts
from server.facts import facts
from fastapi import HTTPException

@pytest.mark.parametrize("age,valid", [(0,True),(90,True),(91,False),(-1,False)])
def test_context(age,valid):
    """@main Check date boundaries and confirmed value in captured model inputs. No external calls."""
    issued = date.today()-timedelta(days=age)
    doc = dict(actor="demo",version=1,name="loss.xlsx",
               facts=facts(["Claims history 5 years",f"Issued {issued}"]))
    with patch.object(analysis,"generate",return_value={}) as call:
        analysis.score({"confirmed":3000000},[doc])
    data=call.call_args.args[2]
    assert data["as_of"]==date.today().isoformat()
    assert data["current_claims_history"] is valid
    assert data["confirmed"]==3000000
    assert data["documents"][0]["issued"]==issued.isoformat()

def test_allowance(monkeypatch,caplog):
    """@main Simulate local allowance exhaustion and verify redacted diagnosis without outbound calls."""
    monkeypatch.setenv("ENABLE_AI","1")
    monkeypatch.setenv("AI_PROVIDER","openrouter")
    monkeypatch.setenv("OPENROUTER_API_KEY","fake")
    with patch.object(analysis,"infer_openrouter",side_effect=HTTPException(429,"private")):
        assert analysis.generate("demo","",{},analysis.Signals)=={}
    assert "app_allowance" in caplog.text and "private" not in caplog.text
