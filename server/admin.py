from fastapi import Request
from fastapi.responses import Response
from .db import DB,Row,require
from .training import filtered
from .analytics import summarize
from .embedding_provider import configured_model
from .live_retrieval_settings import hybrid_disabled
from .underwriting_guide import current_guide
from .ai_configuration import DEFAULT_PROMPT,SCOPES,current_configuration

def admin(request:Request,db:DB,user:Row,q:Row) -> Response:
    """@helper Load staff, policy delivery and optional dataset information for a verified administrator."""
    from .views import page
    require(user["role"]=="Admin")
    if q.get("analytics")=="1":
        cases=db.execute("select id,broker,owner_email,body from cases order by created desc").fetchall()
        summary=summarize(db,cases,q.get("case_filter",""))
        return page(request,"admin",analytics_summary=summary,u=user,alerts=[])
    if q.get("ai_config")=="1":
        config=current_configuration(db)
        skill=next((item for item in config["settings"]["skills"] if item["id"]==q.get("skill")),None)
        return page(request,"admin",u=user,ai_config=config,default_prompt=DEFAULT_PROMPT,
                    scopes=SCOPES,skill=skill,alerts=[])
    if q.get("guide")=="1":
        return page(request,"admin",u=user,guide=current_guide(db),alerts=[])
    dataset="dataset" in q
    staff=db.execute("select * from people where role!='Broker' order by name").fetchall()
    examples=filtered(db,q) if dataset else []
    model=configured_model() if dataset else ""
    embedding_states={}
    if model and examples:
        rows=db.execute("""select example_id,vector is not null as ready,attempts
            from precedent_embeddings where model=%s and example_id=any(%s)""",
            (model,[e["id"] for e in examples])).fetchall()
        embedding_states={r["example_id"]:("Ready" if r["ready"] else "Retrying" if r["attempts"] else "Queued")
                          for r in rows}
    runs=db.execute("select * from samples where result->>'mode'<>'Retrieval' order by id desc limit 10").fetchall()
    holdouts=db.execute("""select c.id,c.body->>'name' as name,c.body->>'coverage' as coverage
        from evaluation_holdouts h join cases c on c.id=h.cid order by h.created desc""").fetchall() if dataset else []
    history=db.execute("""select id,created,result->>'case' as case_id from samples
        where result->>'mode'='Retrieval' order by id desc limit 10""").fetchall() if dataset else []
    run=q.get("retrieval","")
    retrieval=db.execute("select id,result from samples where id=%s and result->>'mode'='Retrieval'",
                         (run,)).fetchone() if dataset and run.isdigit() and len(run)<19 else None
    categories={"Contested","Override","No recommendation","Historical","Staff draft edits","Released decision"}
    for r in db.execute("select tags from examples"):
        categories.update(r["tags"])
    jobs=db.execute("select cid,kind,status,attempts,receipt from jobs order by due desc limit 20").fetchall()
    return page(request,"admin",u=user,staff=staff,dataset=dataset,examples=examples,
                runs=runs,categories=sorted(categories),q=q,jobs=jobs,alerts=[],holdouts=holdouts,
                retrieval_history=history,retrieval=retrieval,embedding_enabled=bool(model),embedding_states=embedding_states,
                live_hybrid_disabled=hybrid_disabled(db) if dataset else False)
