"""Verify embedding model selection, provider contract and call allowance without network access."""
from datetime import datetime,timezone
from math import hypot

import httpx
import pytest
from fastapi import HTTPException
from server import embedding_provider


def test_configured_embedding_model(monkeypatch):
    """@main Verify opt-in, a required key, the default model and an explicit override."""
    monkeypatch.setenv("ENABLE_EMBEDDINGS","0")
    monkeypatch.setenv("OPENROUTER_API_KEY","test-key")
    assert embedding_provider.configured_model()==""
    monkeypatch.setenv("ENABLE_EMBEDDINGS","1")
    monkeypatch.delenv("OPENROUTER_API_KEY")
    assert embedding_provider.configured_model()==""
    monkeypatch.setenv("OPENROUTER_API_KEY","test-key")
    monkeypatch.delenv("EMBEDDING_MODEL",raising=False)
    assert embedding_provider.configured_model()=="openai/text-embedding-3-small"
    monkeypatch.setenv("EMBEDDING_MODEL","test/alternative-embedding")
    assert embedding_provider.configured_model()=="test/alternative-embedding"


@pytest.mark.parametrize("payload,valid",[
    ([2.]*1536,True),([1.],False),([0.]*1536,False),([1e308]*1536,False),
])
def test_embedding_request_and_allowance(client,monkeypatch,payload,valid):
    """@main Check the outbound request, normalize valid vectors and enforce the daily cap before a second call."""
    from server.db import connect
    day=datetime(2099,6,1,tzinfo=timezone.utc)
    counter="embeddings:2099-06-01"
    calls=[]

    class Clock:
        """Fixed UTC clock for a disposable allowance counter."""

        @staticmethod
        def now(zone):
            """@helper Return the fixed time in the timezone requested by the adapter."""
            return day.astimezone(zone)

    def post(url,**kwargs):
        """@helper Capture the request and return a synthetic OpenRouter response."""
        calls.append(kwargs["json"])
        return httpx.Response(200,json={"data":[{"embedding":payload}]},request=httpx.Request("POST",url))

    monkeypatch.setattr(embedding_provider,"datetime",Clock)
    monkeypatch.setattr(embedding_provider.httpx,"post",post)
    monkeypatch.setenv("EMBEDDING_DAILY_CALLS","1")
    monkeypatch.setenv("OPENROUTER_API_KEY","test-key")
    with connect() as db:
        db.execute("delete from counters where id=%s",(counter,))
    try:
        if valid:
            assert hypot(*embedding_provider.embed("synthetic linen cleaning","test/model"))==pytest.approx(1)
        else:
            with pytest.raises(ValueError,match="Invalid embedding"):
                embedding_provider.embed("synthetic linen cleaning","test/model")
        with pytest.raises(HTTPException) as capped:
            embedding_provider.embed("second request","test/model")
        assert capped.value.status_code==429
        assert calls==[{"model":"test/model","dimensions":1536,"input":"synthetic linen cleaning"}]
    finally:
        with connect() as db:
            db.execute("delete from counters where id=%s",(counter,))
