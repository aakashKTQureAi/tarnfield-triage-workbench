"""Verify durable indexing and immediate exclusion of stale or unapproved vectors."""
from psycopg.types.json import Jsonb
from server import embedding_queue
from server.hybrid_search import semantic


def test_embedding_lifecycle(client,monkeypatch):
    """@main Check retry, re-embedding, model isolation and exclusion without waiting for a worker tick."""
    from server.db import connect,uid
    key,model=uid(),uid()
    monkeypatch.setattr(embedding_queue,"configured_model",lambda:model)

    def outage(*args):
        """@helper Simulate one failed embedding request."""
        raise TimeoutError

    monkeypatch.setattr(embedding_queue,"embed",outage)
    with connect() as db:
        data=Jsonb({"case":{"coverage":"Property","operations":"commercial laundry"}})
        db.execute("""insert into examples(id,reason,outcome,data,status,search_description)
            values(%s,'Historical','Quote',%s,'Approved','Commercial linen washing')""",(key,data))
    try:
        assert embedding_queue.maintain_embeddings()
        with connect() as db:
            pending=db.execute("select attempts,vector from precedent_embeddings where example_id=%s",(key,)).fetchone()
            assert pending=={"attempts":1,"vector":None}
            db.execute("update precedent_embeddings set due=now() where example_id=%s",(key,))
        monkeypatch.setattr(embedding_queue,"embed",lambda *_:[1.,0.])
        assert embedding_queue.maintain_embeddings()
        with connect() as db:
            assert [r["id"] for r in semantic(db,"current","Property",model,[1.,0.])]==[key]
            assert semantic(db,"current","Both",model,[1.,0.])==[]
            assert semantic(db,"current","Property","retired",[1.,0.])==[]
            db.execute("update examples set search_description='Industrial linen cleaning' where id=%s",(key,))
            assert semantic(db,"current","Property",model,[1.,0.])==[]
            embedding_queue.enqueue(db,model,key)
        assert embedding_queue.maintain_embeddings()
        with connect() as db:
            assert semantic(db,"current","Property",model,[1.,0.])
            db.execute("update examples set status='Excluded' where id=%s",(key,))
            assert semantic(db,"current","Property",model,[1.,0.])==[]
    finally:
        with connect() as db:
            db.execute("delete from examples where id=%s",(key,))
