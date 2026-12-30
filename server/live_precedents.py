"""Combine keyword and available semantic retrieval during live precedent review."""
from .db import DB,Row
from .embedding_provider import configured_model,embed
from .hybrid_search import fuse,semantic
from .precedents import retrieve
from .live_retrieval_settings import hybrid_disabled


def has_vectors(db:DB,model:str,coverage:str,cid:str) -> bool:
    """@helper Report whether an eligible embedding can be searched for this coverage."""
    return db.execute("""select 1 from precedent_corpus e
        join precedent_embeddings v on v.example_id=e.id and v.description=e.search_description
        where v.model=%s and v.vector is not null and e.coverage=%s and e.cid is distinct from %s limit 1""",
        (model,coverage,cid)).fetchone() is not None


def live_matches(db:DB,cid:str,coverage:str,operations:str) -> tuple[list[Row],str]:
    """@main Return the top five and actual strategy used. Fall back when hybrid search has no usable vectors."""
    model=configured_model()
    if not model or hybrid_disabled(db) or not operations.strip() or not has_vectors(db,model,coverage,cid):
        return retrieve(db,cid,coverage,operations),"keyword"
    try:
        vector=embed(operations[:1000],model)
    except Exception:
        return retrieve(db,cid,coverage,operations),"keyword"
    vectors=semantic(db,cid,coverage,model,vector)
    if not vectors:
        return retrieve(db,cid,coverage,operations),"keyword"
    return fuse(retrieve(db,cid,coverage,operations,20),vectors),"hybrid"
