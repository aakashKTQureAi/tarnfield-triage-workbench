"""Verify the admin override and the live search behavior it controls."""
from conftest import login
from server import live_precedents
from server.live_retrieval_settings import hybrid_disabled


def test_admin_can_pause_live_hybrid(client,monkeypatch):
    """@main Verify authorization, persistence, zero vector calls while paused, and resumption."""
    from server.db import connect
    config=dict(op="change_live_retrieval",search_mode="keyword")
    calls=[]
    monkeypatch.setattr(live_precedents,"configured_model",lambda:"test/model")
    monkeypatch.setattr(live_precedents,"retrieve",lambda *_:[dict(id="keyword",cid=None)])

    def has_vectors(*args):
        """@helper Record when live retrieval starts the vector path."""
        calls.append("vectors")
        return True

    def embed(*args):
        """@helper Record use of the embedding provider and return a synthetic query vector."""
        calls.append("embedding")
        return [1.,0.]

    monkeypatch.setattr(live_precedents,"has_vectors",has_vectors)
    monkeypatch.setattr(live_precedents,"embed",embed)
    monkeypatch.setattr(live_precedents,"semantic",lambda *_:[dict(id="semantic",cid=None)])
    with connect() as db:
        original=hybrid_disabled(db)
    try:
        login(client,0)
        assert client.post("/",data=config).status_code==403
        login(client,6)
        response=client.post("/",data=config)
        assert response.status_code==200 and "Keyword only." in response.text
        assert "Allow hybrid search" in client.get("/?dataset=1&view=search").text
        with connect() as db:
            assert hybrid_disabled(db)
            assert live_precedents.live_matches(db,"new","Property","printing")[1]=="keyword"
        assert calls==[]
        response=client.post("/",data={**config,"search_mode":"automatic"})
        assert response.status_code==200 and "Use keywords only" in response.text
        with connect() as db:
            assert not hybrid_disabled(db)
            assert live_precedents.live_matches(db,"new","Property","printing")[1]=="hybrid"
        assert calls==["vectors","embedding"]
    finally:
        with connect() as db:
            db.execute("update live_retrieval_settings set hybrid_disabled=%s where singleton",(original,))
