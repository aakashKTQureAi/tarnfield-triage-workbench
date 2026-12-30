"""Rank eligible underwriting precedents with indexed PostgreSQL keyword search."""
import re
from .db import DB,Row

STOPWORDS={"and","are","for","from","inc","into","llc","ltd","the","that","this","with","business","company","services"}


def keywords(operations:str) -> list[str]:
    """@helper Extract up to 20 unique non-generic English tokens from business operations."""
    terms=re.findall(r"[a-z]{3,24}",operations.casefold())
    return list(dict.fromkeys(term for term in terms if term not in STOPWORDS))[:20]


def retrieve(db:DB,cid:str,coverage:str,operations:str) -> list[Row]:
    """@main Return up to five ranked approved decisions matching coverage and operation keywords."""
    terms=keywords(operations)
    if not coverage or not terms:
        return []
    return db.execute("""
        with search as (select to_tsquery('simple',%s) as query), eligible as (
            select distinct on (coalesce(e.cid,e.id)) e.id,e.cid,e.outcome,e.added,
                e.data->'case'->>'operations' as operations,
                ts_rank(to_tsvector('simple',coalesce(e.data->'case'->>'operations','')),search.query) as rank
            from examples e cross join search
            left join cases c on c.id=e.cid
            left join evaluation_holdouts h on h.cid=e.cid
            where e.status='Approved' and e.outcome in ('Quote','Decline','Refer')
              and e.data->'case'->>'coverage'=%s and e.cid is distinct from %s and h.cid is null
              and to_tsvector('simple',coalesce(e.data->'case'->>'operations','')) @@ search.query
              and (e.reason='Historical' and e.cid is null or
                   c.body->>'stage'='Decision made' and coalesce(c.body->>'sent','')<>''
                   and c.body->'reviews'->-1->>'time'=e.data->'review'->>'time'
                   and c.body->'reviews'->-1->>'choice'=e.outcome)
            order by coalesce(e.cid,e.id),rank desc,e.added desc,e.id
        )
        select id,cid,outcome,operations from eligible order by rank desc,added desc,id limit 5
        """,(" | ".join(terms),coverage,cid)).fetchall()
