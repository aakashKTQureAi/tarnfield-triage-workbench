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

def test_verified_finding():
    """@main Check that reviewed warnings are distinguished from open requests in staff drafts."""
    case=dict(files=[],review_needed=False,finding="Checked today",warnings=["Old warning"],
              reasons=["Old reason"],confirmed=3000000,total=3000000,exception=False)
    with patch.object(staff_drafts,"generate",return_value={}) as call:
        staff_drafts.prepare_staff_draft(case,"staff")
    data=call.call_args.args[2]
    assert data["finding"]=="Checked today" and data["confirmed"]==3000000
    assert "warnings" not in data and "reasons" not in data
    assert case["warnings"]==["Old warning"]

def test_allowance(monkeypatch,caplog):
    """@main Simulate local allowance exhaustion and verify redacted diagnosis without outbound calls."""
    monkeypatch.setenv("ENABLE_AI","1")
    monkeypatch.setenv("AI_PROVIDER","openrouter")
    monkeypatch.setenv("OPENROUTER_API_KEY","fake")
    with patch.object(analysis,"infer_openrouter",side_effect=HTTPException(429,"private")):
        assert analysis.generate("demo","",{},analysis.Signals)=={}
    assert "app_allowance" in caplog.text and "private" not in caplog.text


@pytest.mark.parametrize("case,hide", [
    ({},False), ({"confirmed":3000000},True), ({"confirmed":2000000},False),
    ({"confirmed":3000000,"replies":["old.xlsx"]},False),
    ({"confirmed":3000000,"additional_buildings":[{}]},False),
])
def test_scoring_notes(case,hide):
    """@main Compare original, revised and ambiguous evidence excerpts without changing stored facts."""
    lines=["Sheet row 1: Building value 2000000","Sheet row 2: Building value 4000000 prior fire"]
    document=dict(name="old.xlsx",facts=facts(lines))
    excerpt=analysis.scoring_notes(case,document)
    assert ("2000000" not in excerpt) is hide
    assert "4000000 prior fire" in excerpt
    assert "2000000" in document["facts"]["notes"]


@pytest.mark.parametrize("total,exception,level,tier",[
    (51_000_000,False,0,"CUO"),(12_000_000,False,0,"Senior"),
    (3_000_000,True,0,"Senior"),(12_000_000,False,1,None)])
def test_decision_reason(total,exception,level,tier):
    """@main Check server authority wording at each tier without invoking a model."""
    case=dict(total=total,exception=exception,level=level)
    reason=staff_drafts.decision_reason(case,"Existing rationale")
    assert reason.endswith(f"Refer to {tier}.") if tier else reason=="Existing rationale"
