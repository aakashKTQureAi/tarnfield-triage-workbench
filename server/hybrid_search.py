"""Compare indexed keywords with vector similarity for live and offline retrieval."""
from collections import defaultdict
from .db import DB,Row
from .precedents import retrieve


def semantic(db:DB,cid:str,coverage:str,model:str,vector:list[float]) -> list[Row]:
    """@helper Rank at most 20 eligible cases by exact dot product of normalized vectors."""
    return db.execute("""
        with matches as (
            select distinct on (coalesce(e.cid,e.id)) e.id,e.cid,e.outcome,e.operations,e.search_description,r.score
            from precedent_corpus e join precedent_embeddings v on v.example_id=e.id
            cross join lateral (select sum(a::double precision*b) as score
                from unnest(v.vector,%s::real[]) as items(a,b)) r
            where e.cid is distinct from %s and e.coverage=%s
              and v.model=%s and cardinality(v.vector)=%s and v.description=e.search_description
              and r.score>0
            order by coalesce(e.cid,e.id),r.score desc,e.id
        ) select id,cid,outcome,operations,search_description from matches order by score desc,id limit 20
        """,(vector,cid,coverage,model,len(vector))).fetchall()


def fuse(lexical:list[Row],vectors:list[Row]) -> list[Row]:
    """@helper Merge two rankings by reciprocal rank and return five distinct cases."""
    scores:dict[str,float]=defaultdict(float)
    entries:dict[str,Row]={}
    for ranking in (lexical,vectors):
        for rank,row in enumerate(ranking,1):
            key=row["cid"] or row["id"]
            scores[key]+=1/(60+rank)
            entries.setdefault(key,row)
    strongest=sorted(scores,key=lambda key:(-scores[key],key))[:5]
    return [entries[key] for key in strongest]


def compare_rankings(db:DB,cid:str,coverage:str,text:str,model:str,vector:list[float]) -> Row:
    """@main Return keyword and fused top-five orders plus a pooled candidate list with stable aliases."""
    lexical=retrieve(db,cid,coverage,text,20)
    vectors=semantic(db,cid,coverage,model,vector)
    keywords=lexical[:5]
    hybrid=fuse(lexical,vectors)
    entries={row["cid"] or row["id"]:row for row in keywords+hybrid}
    pool=sorted(entries)
    aliases={key:f"Case {i}" for i,key in enumerate(pool,1)}
    return {"keywords":[aliases[r["cid"] or r["id"]] for r in keywords],
            "hybrid":[aliases[r["cid"] or r["id"]] for r in hybrid],"vector_matches":len(vectors),
            "candidates":[{"alias":aliases[key],"description":entries[key]["search_description"]} for key in pool]}
