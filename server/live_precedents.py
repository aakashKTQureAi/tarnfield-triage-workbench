"""Apply the admin-selected retrieval strategy during live precedent review."""
from .db import DB,Row
from .embedding_provider import configured_model,embed
from .hybrid_search import fuse,semantic
from .precedent_settings import active_model,has_vectors
from .precedents import retrieve


def live_matches(db:DB,cid:str,coverage:str,operations:str) -> tuple[list[Row],str]:
    """@main Return the top five and actual strategy used. Fall back when hybrid search has no usable vectors."""
    model=active_model(db)
    if not model or model!=configured_model() or not operations.strip() or not has_vectors(db,model,coverage,cid):
        return retrieve(db,cid,coverage,operations),"keyword"
    try:
        vector=embed(operations[:1000],model)
    except Exception:
        return retrieve(db,cid,coverage,operations),"keyword"
    vectors=semantic(db,cid,coverage,model,vector)
    if not vectors:
        return retrieve(db,cid,coverage,operations),"keyword"
    return fuse(retrieve(db,cid,coverage,operations,20),vectors),"hybrid"
