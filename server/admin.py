from fastapi import Request
from fastapi.responses import Response
from .db import DB,Row,require
from .training import filtered
from .analytics import summarize

def admin(request:Request,db:DB,user:Row,q:Row) -> Response:
    """@helper Load staff, policy delivery and optional dataset information for a verified administrator."""
    from .views import page
    require(user["role"]=="Admin")
    if q.get("analytics")=="1":
        cases=db.execute("select id,broker,owner_email,body from cases order by created desc").fetchall()
        summary=summarize(db,cases,q.get("case_filter",""))
        return page(request,"admin",analytics_summary=summary,u=user,alerts=[])
    dataset="dataset" in q
    staff=db.execute("select * from people where role!='Broker' order by name").fetchall()
    examples=filtered(db,q) if dataset else []
    runs=db.execute("select * from samples order by id desc limit 10").fetchall()
    categories={"Contested","Override","No recommendation","Historical","Staff draft edits","Released decision"}
    for r in db.execute("select tags from examples"):
        categories.update(r["tags"])
    jobs=db.execute("select cid,kind,status,attempts,receipt from jobs order by due desc limit 20").fetchall()
    return page(request,"admin",u=user,staff=staff,dataset=dataset,examples=examples,
                runs=runs,categories=sorted(categories),q=q,jobs=jobs,alerts=[])
