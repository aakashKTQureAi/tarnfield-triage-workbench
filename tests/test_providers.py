from unittest.mock import MagicMock
import pytest
from fastapi import HTTPException
from uuid import uuid4

def test_ai(client,monkeypatch):
    """@main Exercise mock structured extraction, assessment, caps and abstention. No external requests."""
    from server import ai
    from server.analysis import explain,Signals,score,Explanation
    from server.vision import enrich
    from server.facts import facts
    monkeypatch.setenv("AI_PROVIDER","openai")
    monkeypatch.setenv("ENABLE_AI","1")
    monkeypatch.setenv("OPENAI_API_KEY","local-test")
    monkeypatch.setenv("AI_MAX_CALLS","100000")
    monkeypatch.setenv("AI_USER_CALLS","3")
    fake=MagicMock()
    monkeypatch.setattr(ai,"OpenAI",fake)
    output=fake.return_value.responses.parse.return_value
    output.output_parsed=ai.Reading(amount=2000000,source="p. 1",history=False,years=0,issued="",fire=False,
        unreadable=False,exception=False,notes="Shop",confidence=.95,fit=.87,flags=[])
    actor=uuid4().hex
    f=enrich(actor,b"bytes","image/jpeg",[],facts([]))
    assert f["values"][0]["amount"]==2000000
    output.output_parsed=Signals(confidence=.9,fit=.1,flags=[],reasons=["Documented exception"])
    assert score({},[dict(actor=actor,name="test",version=1,facts=f)])["fit"]==.1
    output.output_parsed=Explanation(summary="Sample")
    s={"advice":"Refer"}
    explain(s,actor)
    assert s["summary"]=="Sample" and s["advice"]=="Refer"
    with pytest.raises(HTTPException):
        ai.reserve(actor)
    assert "flags" in enrich(actor,b"bytes","image/jpeg",[],facts([]))

def test_reconcile(monkeypatch):
    """@main Check read-before-create after an ambiguous response. Mock HTTP and return no external data."""
    from server import jobs
    monkeypatch.setattr(jobs,"LOCAL",False)
    monkeypatch.setenv("POLICY_URL","https://example.invalid")
    monkeypatch.setenv("POLICY_TOKEN","placeholder")
    fake=MagicMock()
    monkeypatch.setattr(jobs.httpx,"Client",fake)
    api=fake.return_value.__enter__.return_value
    api.get.return_value.status_code=200
    api.get.return_value.json.return_value={"case":"c","id":"receipt"}
    assert jobs.deliver(dict(kind="policy",payload={},cid="c"))=="receipt"
    api.post.assert_not_called()
