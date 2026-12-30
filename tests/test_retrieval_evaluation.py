"""Verify held-out comparison, semantic recall and blind grading through the admin UI."""
from psycopg.types.json import Jsonb
from conftest import create,login
from server import retrieval_eval


def test_blind_retrieval_comparison(client,monkeypatch):
    """@main Run both searches on a real held-out case and prove vector matches improve recall in the fixture."""
    from server.db import connect,uid
    key,model=uid(),uid()
    login(client,0)
    case=create(client,"2000000")
    cid=case["cid"]
    with connect() as db:
        db.execute("insert into evaluation_holdouts(cid,actor) values(%s,'user6@example.test')",(cid,))
        data=Jsonb({"case":{"coverage":"Property","operations":"industrial linen cleaning","files":[]},
                   "review":{"reason":"Synthetic fixture","advice":"Quote"}})
        db.execute("""insert into examples(id,reason,outcome,data,status,search_description)
            values(%s,'Historical','Quote',%s,'Approved','Industrial linen cleaning')""",(key,data))
        db.execute("""insert into precedent_embeddings(example_id,model,description,vector)
            values(%s,%s,'Industrial linen cleaning',array[1.0,0.0])""",(key,model))
    monkeypatch.setattr(retrieval_eval,"configured_model",lambda:model)
    monkeypatch.setattr(retrieval_eval,"embed",lambda *_:[1.,0.])
    params=dict(op="compare_retrieval",holdout_case=cid,search_query="commercial washhouse",deidentified="yes")
    try:
        assert client.post("/",data=params).status_code==403
        login(client,6)
        response=client.post("/",data=params)
        assert response.status_code==200 and "Industrial linen cleaning" in response.text
        assert "Hybrid order:" not in response.text and "Save grades and reveal rankings" in response.text
        run=response.url.params["retrieval"]
        graded=client.post("/",data={"op":"grade_retrieval","retrieval":run,"Case 1":"Useful"})
        assert graded.status_code==200 and "Hybrid order: Case 1" in graded.text
        assert "Keyword order: No matches" in graded.text and "1 useful" in graded.text
    finally:
        with connect() as db:
            db.execute("delete from examples where id=%s",(key,))
