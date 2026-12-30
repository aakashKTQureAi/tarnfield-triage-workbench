"""Generate bounded, normalized embeddings for approved retrieval descriptions."""
from datetime import datetime,timezone
from math import hypot,isfinite
from os import getenv
import httpx
from .db import connect,require


def configured_model() -> str:
    """@helper Return the active evaluation model, or an empty string unless embeddings are explicitly enabled."""
    if getenv("ENABLE_EMBEDDINGS")=="1" and getenv("OPENROUTER_API_KEY"):
        return getenv("EMBEDDING_MODEL","openai/text-embedding-3-small")
    return ""


def embed(text:str,model:str) -> list[float]:
    """@main Embed a short approved description. Reserve one capped call and return a unit vector."""
    key=getenv("OPENROUTER_API_KEY")
    require(key and model and text.strip() and len(text)<=1000,"Embedding configuration or text unavailable",422)
    day=datetime.now(timezone.utc).date()
    with connect() as db:
        row=db.execute("""insert into counters values(%s,1) on conflict(id)
            do update set amount=counters.amount+1 returning amount""",(f"embeddings:{day}",)).fetchone()
        require(row and row["amount"]<=int(getenv("EMBEDDING_DAILY_CALLS","50")),"Daily embedding allowance reached",429)
    response=httpx.post("https://openrouter.ai/api/v1/embeddings",
        headers={"Authorization":f"Bearer {key}"},
        json={"model":model,"dimensions":1536,"input":text},timeout=10)
    response.raise_for_status()
    vector=[float(value) for value in response.json()["data"][0]["embedding"]]
    norm=hypot(*vector)
    if len(vector)!=1536 or not isfinite(norm) or norm==0:
        raise ValueError("Invalid embedding")
    return [value/norm for value in vector]
