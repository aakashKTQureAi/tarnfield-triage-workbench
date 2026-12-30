"""Verify precedent comparison through normal submission and review."""
from psycopg.types.json import Jsonb

def test_comparison_on_submission(client,monkeypatch):
    """@main Exercise real intake, historical retrieval and advisory-only comparison."""
    from conftest import login
    from server import assessment,precedent_review
    from server.db import connect,uid

    def signals(*args):
        """@helper Return sufficient evidence and favorable original fit."""
        return dict(confidence=.99,fit=.94,flags=[],reasons=["Current schedule supports the initial assessment."])

    def comparison(*args):
        """@helper Simulate the second model response once a precedent has been selected."""
        assert args[2]["baseline"]["choice"]=="Quote"
        assert args[2]["precedents"][0]["shared_keywords"]==["printing","workshop"]
        return dict(choice="Abstain",reason="Underwriter should confirm the current fire safeguards.")

    monkeypatch.setattr(assessment,"score",signals)
    monkeypatch.setattr(precedent_review,"generate",comparison)
    key=uid()
    with connect() as db:
        data=Jsonb({"case":{"coverage":"Property","operations":"printing workshop"}})
        db.execute("insert into examples(id,reason,outcome,data,status) values(%s,'Historical','Decline',%s,'Approved')",(key,data))
    try:
        login(client,0)
        draft=client.post("/",data=dict(op="sample",sample="Complete evidence"))
        cid=draft.url.params["case"]
        assert client.post("/",data=dict(op="submit",cid=cid,version=1,name="Printing demo",coverage="Property",
            building="2000000",locations="Mill",address="MA",start="2027-10-01",
            agency="Elm",operations="Commercial printing workshop",whatsapp="yes")).status_code==200
        with connect() as db:
            row=db.execute("select * from cases where id=%s",(cid,)).fetchone()
        s=row["body"]
        assert s["original_advice"]=="Quote" and s["advice"]=="Abstain"
        assert key in s["precedent_comparison"]["examples"]
        assert s["stage"]=="Under review" and not s["review_needed"] and s["reviews"]==[]
        login(client,int(row["owner_email"][4]))
        assert "Initial recommendation: Quote." in client.get("/?case="+cid).text
    finally:
        with connect() as db:
            db.execute("delete from examples where id=%s",(key,))
