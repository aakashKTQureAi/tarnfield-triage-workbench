"""Verify bounded SQL retrieval and model-independent precedent safeguards."""
from psycopg.types.json import Jsonb
from server.precedents import retrieve
from server.precedent_review import compare_precedents


def test_retrieve_top_five(client):
    """@main Verify indexed keyword hits are ranked, limited and filtered before reaching the model."""
    from server.db import connect,uid

    with connect() as db:
        best=uid()
        ids=[best]+[uid() for _ in range(8)]
        for index,key in enumerate(ids):
            coverage="General liability" if index==7 else "Property"
            status="Excluded" if index==8 else "Approved"
            operations=("lithography flexography" if index==0 or index>=7 else "lithography")
            data=Jsonb({"case":{"coverage":coverage,"operations":operations}})
            db.execute("insert into examples(id,reason,outcome,data,status) values(%s,'Historical','Quote',%s,%s)",
                       (key,data,status))
        result=retrieve(db,"fresh-case","Property","lithography flexography")
        assert len(result)==5 and result[0]["id"]==best
        assert not {r["id"] for r in result}.intersection(ids[7:])
        assert retrieve(db,"fresh-case","Property","unrelatedword")==[]
        db.rollback()


def test_reconsider_without_changing_authority(monkeypatch):
    """@main Verify review flags and limits gate precedent use, and a revised advisory preserves first-pass scores."""
    from server import precedent_review

    def candidates(*args):
        """@helper Return a private comparison record for the test."""
        return [dict(id="internal-example",outcome="Quote",operations="printing ConfidentialKeyword")],"keyword"

    def compare(*args):
        """@helper Assert unused historical terms stay private and return a revised advisory."""
        assert args[2]["precedents"]==[dict(number=1,outcome="Quote",shared_keywords=["printing"])]
        return dict(choice="Abstain",reason="Verify the current sprinkler details.")

    monkeypatch.setattr(precedent_review,"live_matches",candidates)
    monkeypatch.setattr(precedent_review,"generate",compare)
    s=dict(total=12_000_000,exception=False,level=0,review_needed=False,confidence=.94,fit=.91,
           advice="Refer",reason="Authority required",coverage="Property",operations="printing",reasons=[])
    compare_precedents(None,dict(id="new",body=s),"actor")
    assert s["advice"]=="Refer" and "precedent_comparison" not in s
    s.update(total=2_000_000,advice="Quote",reason="Documented fit")
    compare_precedents(None,dict(id="new",body=s),"actor")
    assert s["advice"]=="Abstain" and s["confidence"]==.94 and s["fit"]==.91
    assert s["precedent_comparison"]["baseline"]["choice"]=="Quote"
