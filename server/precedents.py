"""Rank eligible underwriting precedents with indexed PostgreSQL keyword search."""
import re
from .db import DB,Row

STOPWORDS={"and","are","for","from","inc","into","llc","ltd","the","that","this","with","business","company","services"}


def keywords(operations:str) -> list[str]:
    """@helper Extract up to 20 unique non-generic English tokens from business operations."""
    terms=re.findall(r"[a-z]{3,24}",operations.casefold())
    return list(dict.fromkeys(term for term in terms if term not in STOPWORDS))[:20]


def retrieve(db:DB,cid:str,coverage:str,operations:str,limit:int=5) -> list[Row]:
    """@main Rank eligible decisions by coverage and keywords. Return five by default, with a wider offline comparison pool."""
    terms=keywords(operations)
    if not coverage or not terms:
        return []
    return db.execute("""
        with search as (select to_tsquery('simple',%s) as query), eligible as (
            select distinct on (coalesce(e.cid,e.id)) e.id,e.cid,e.outcome,e.added,
                e.operations,e.search_description,
                ts_rank(to_tsvector('simple',coalesce(e.operations,'')),search.query) as rank
            from precedent_corpus e cross join search
            where e.coverage=%s and e.cid is distinct from %s
              and to_tsvector('simple',coalesce(e.operations,'')) @@ search.query
            order by coalesce(e.cid,e.id),rank desc,e.added desc,e.id
        )
        select id,cid,outcome,operations,search_description from eligible order by rank desc,added desc,id limit %s
        """,(" | ".join(terms),coverage,cid,max(1,min(limit,20)))).fetchall()
