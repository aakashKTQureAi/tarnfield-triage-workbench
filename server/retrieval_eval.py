"""Keep held-out retrieval experiments separate from production underwriting."""
from time import monotonic
from psycopg.types.json import Jsonb
from .db import DB,Row,require
from .embedding_provider import configured_model,embed
from .hybrid_search import compare_rankings
from .records import event


def evaluate_retrieval(db:DB,user:Row,f:Row) -> str:
    """@main Run an authorized held-out retrieval comparison and return its admin results URL."""
    require(user["role"]=="Admin")
    cid=f.get("holdout_case","")
    case=db.execute("""select c.body->>'coverage' as coverage from evaluation_holdouts h
        join cases c on c.id=h.cid where h.cid=%s""",(cid,)).fetchone()
    require(case and case["coverage"],"Choose a held-out case with a known coverage type.",422)
    text=f.get("search_query","")
    require(f.get("deidentified") and 0<len(text)<=1000,"Supply a de-identified description of up to 1,000 characters.",422)
    model=configured_model()
    require(model,"Enable embeddings and configure the OpenRouter key to compare rankings.",409)
    started=monotonic()
    try:
        vector=embed(text,model)
    except Exception:
        require(False,"Embeddings were unavailable. Keyword search is still active.",503)
        raise AssertionError
    assert case is not None
    result=compare_rankings(db,cid,case["coverage"],text,model,vector)
    result.update(mode="Retrieval",case=cid,model=model,elapsed_ms=round((monotonic()-started)*1000))
    saved=db.execute("insert into samples(author,choices,result) values(%s,%s,%s) returning id",
                     (user["email"],[],Jsonb(result))).fetchone()
    assert saved is not None
    event(db,user,"Retrieval comparison",{"case":cid,"model":model,"run":saved["id"]})
    return f"/?dataset=1&retrieval={saved['id']}#retrieval-evaluation"


def grade_retrieval(db:DB,user:Row,f:Row) -> str:
    """@main Save blind candidate grades once, then expose source rankings and their scores."""
    require(user["role"]=="Admin")
    run=f.get("retrieval","")
    require(run.isdigit() and len(run)<19,"Choose a retrieval run",422)
    saved=db.execute("select result from samples where id=%s and result->>'mode'='Retrieval' for update",(run,)).fetchone()
    require(saved,"Retrieval run unavailable",404)
    assert saved is not None
    result=saved["result"]
    require("grades" not in result,"Retrieval run already graded",409)
    grades={r["alias"]:f.get(r["alias"],"") for r in result["candidates"]}
    require(grades and all(v in ("Useful","Partly useful","Misleading") for v in grades.values()),
            "Grade each candidate before revealing the rankings.",422)
    result["grades"]=grades
    result["metrics"]={kind:{"useful":sum(grades[alias]=="Useful" for alias in result[kind]),
                             "misleading":sum(grades[alias]=="Misleading" for alias in result[kind])}
                       for kind in ("keywords","hybrid")}
    db.execute("update samples set result=%s where id=%s",(Jsonb(result),run))
    event(db,user,"Retrieval relevance graded",{"run":run,"metrics":result["metrics"]})
    return f"/?dataset=1&retrieval={run}#retrieval-evaluation"
