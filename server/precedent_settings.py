"""Persist the administrator-selected live precedent search strategy."""
from .db import DB,Row,require
from .embedding_provider import configured_model
from .records import event


def active_model(db:DB,lock:bool=False) -> str:
    """@helper Read the selected model, with an optional lock for a settings update."""
    query="select model from precedent_search_settings where singleton"
    row=db.execute(query+(" for update" if lock else "")).fetchone()
    return row["model"] if row else ""


def has_vectors(db:DB,model:str,coverage:str|None=None,cid:str|None=None) -> bool:
    """@helper Test whether current eligible vectors are ready for the model and optional coverage."""
    return db.execute("""select 1 from precedent_corpus e
        join precedent_embeddings v on v.example_id=e.id and v.description=e.search_description
        where v.model=%s and v.vector is not null and (%s::text is null or e.cid is distinct from %s)
          and (%s::text is null or e.coverage=%s) limit 1""",
        (model,cid,cid,coverage,coverage)).fetchone() is not None


def change_search(db:DB,user:Row,f:Row) -> str:
    """@main Allow only admins to switch live search modes. Audit changes and return the settings URL."""
    require(user["role"]=="Admin")
    mode=f.get("search_mode","")
    require(mode in ("keyword","hybrid"),"Choose a search mode.",422)
    prior=active_model(db,lock=True)
    model=configured_model() if mode=="hybrid" else ""
    if mode=="hybrid":
        require(model and has_vectors(db,model),"Enable embeddings and wait for an eligible vector to be ready.",409)
    if prior!=model:
        db.execute("update precedent_search_settings set model=%s where singleton",(model,))
        event(db,user,"Live precedent search changed",{"from":prior or "Keyword","to":model or "Keyword"})
    return "/?dataset=1#live-precedent-search"
