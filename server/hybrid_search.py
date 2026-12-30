"""Compare indexed keywords with vector similarity in an offline retrieval run."""
from collections import defaultdict
from .db import DB,Row
from .precedents import retrieve


def semantic(db:DB,cid:str,coverage:str,model:str,vector:list[float]) -> list[Row]:
    """@helper Rank at most 20 eligible cases by exact dot product of normalized vectors."""
    return db.execute("""
        with matches as (
            select distinct on (coalesce(e.cid,e.id)) e.id,e.cid,e.outcome,e.search_description,r.score
            from precedent_corpus e join precedent_embeddings v on v.example_id=e.id
            cross join lateral (select sum(a::double precision*b) as score
                from unnest(v.vector,%s::real[]) as items(a,b)) r
            where e.cid is distinct from %s and e.coverage=%s
              and v.model=%s and cardinality(v.vector)=%s and v.description=e.search_description
              and r.score>0
            order by coalesce(e.cid,e.id),r.score desc,e.id
        ) select id,cid,outcome,search_description from matches order by score desc,id limit 20
        """,(vector,cid,coverage,model,len(vector))).fetchall()


def compare_rankings(db:DB,cid:str,coverage:str,text:str,model:str,vector:list[float]) -> Row:
    """@main Return keyword and fused top-five orders plus a pooled candidate list with stable aliases."""
    ranked=(retrieve(db,cid,coverage,text,20),semantic(db,cid,coverage,model,vector))
    scores:dict[str,float]=defaultdict(float)
    entries:dict[str,Row]={}
    for ranking in ranked:
        for rank,row in enumerate(ranking,1):
            key=row["cid"] or row["id"]
            scores[key]+=1/(60+rank)
            entries.setdefault(key,row)
    keyword_keys=[r["cid"] or r["id"] for r in ranked[0][:5]]
    hybrid_keys=sorted(scores,key=lambda key:(-scores[key],key))[:5]
    pool=sorted(set(keyword_keys+hybrid_keys))
    aliases={key:f"Case {i}" for i,key in enumerate(pool,1)}
    return {"keywords":[aliases[key] for key in keyword_keys],"hybrid":[aliases[key] for key in hybrid_keys],
            "vector_matches":len(ranked[1]),
            "candidates":[{"alias":aliases[key],"description":entries[key]["search_description"]} for key in pool]}
