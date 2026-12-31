"""Verify published insurer rules flow into document and case checks and stay private."""
from conftest import create,login
from server import analysis,documents
from server.db import connect
from server.underwriting_guide import current_guide


def test_published_rules_reach_new_checks(client,monkeypatch):
    """@main Check admin-only publication, versioned requests and broker visibility."""
    first="Refer any test woodworking shop using a solvent spray booth."
    second="Verify covered occupancy and request a product safety data sheet."
    checked=[]

    def extract(actor,content,mime,lines,base,guide,**configuration):
        """@helper Capture the guide used by document verification without calling the provider."""
        checked.append(guide)
        return {**base,"ai":True}

    def generate(actor,instruction,inputs,schema):
        """@helper Check the latest guide text when the submission is assessed."""
        if schema is analysis.Signals:
            assert second in instruction and first not in instruction
            return dict(confidence=.99,fit=.96,flags=[],reasons=[])
        return {}

    monkeypatch.setattr(documents,"enrich",extract)
    monkeypatch.setattr(analysis,"generate",generate)
    config=dict(op="publish_underwriting_guide",rules=first)
    try:
        login(client,0)
        assert client.post("/",data=config).status_code==403
        login(client,6)
        assert first in client.post("/",data=config).text
        login(client,0)
        draft=create(client,"2000000")
        assert checked[0]["rules"]==first
        login(client,6)
        assert second in client.post("/",data={**config,"rules":second}).text
        login(client,0)
        result=client.post("/",data=draft)
        assert result.status_code==200 and second not in result.text
        assert "Publish rules" not in client.get("/?guide=1").text
        with connect() as db:
            row=db.execute("select body from cases where id=%s",(draft["cid"],)).fetchone()["body"]
            assert row["assessment_guide_version"]==current_guide(db)["id"]
        assert row["files"][0]["facts"]["underwriting_guide_version"]==checked[0]["id"]
    finally:
        login(client,6)
        client.post("/",data={**config,"rules":""})
