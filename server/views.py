from .jobs import broker_message
from .progress import case_progress
from .admin import admin
from .analytics import summarize
from .staff_queue import case_queue
from typing import Any
from fastapi import Request
from fastapi.responses import Response
from fastapi.templating import Jinja2Templates
from .db import Row,DB,ROLES,LOCAL,DEMO,reviewer_mode
from .records import get_case,visible
from .intake import values
from .roles import labels
from .advice import TIERS,next_tier

templates=Jinja2Templates(directory="server/templates")

def page(request:Request,name:str,**fields:Any) -> Response:
    """@helper Return escaped server-rendered HTML for a template and context, with environment-appropriate demo cues."""
    return templates.TemplateResponse(request=request,name=name+".html",context=dict(
        local=LOCAL,roles=ROLES,demo=DEMO,tiers=TIERS,reviewer_sandbox=reviewer_mode(),**fields))

def workspace(request:Request,db:DB,user:Row) -> Response:
    """@main Resolve authorized case, alerts and timeline for a signed-in request. Return only the caller's rendered view."""
    q=dict(request.query_params)
    if user["role"]=="Admin":
        return admin(request,db,user,q)
    cases=[r for r in db.execute("select * from cases order by created desc") if visible(user,r)]
    alerts=db.execute("select * from alerts where email=%s and not seen order by id desc",(user["email"],)).fetchall()
    if q.get("analytics")=="1" and user["role"] in [*TIERS,"Assistant"]:
        summary=summarize(db,cases,q.get("case_filter",""))
        queue={}
        if user["role"] in ("Assistant","Underwriter"):
            queue["staff_queue"]=case_queue(db,user,cases,q.get("queue","mine"),q.get("queue_stage",""))
        return page(request,"case",analytics_summary=summary,u=user,cases=cases,row=None,alerts=alerts,**queue)
    row=None
    if q.get("case"):
        row=get_case(db,user,q["case"])
        db.execute("update alerts set seen=true where email=%s and cid=%s",(user["email"],row["id"]))
        alerts=[a for a in alerts if a["cid"]!=row["id"]]
    elif cases and "new" not in q:
        row=cases[0]
    s=row["body"] if row else {}
    audit=user["role"]=="Auditor"
    events=db.execute("select * from events where cid=%s order by seq",(row["id"],)).fetchall() if row and audit else []
    preview=""
    if s.get("stage")=="Decision made" and not s.get("sent") and user["email"]==s["reviews"][-1]["actor"]:
        preview=broker_message(s)
    progress=case_progress(db,row) if row and s["stage"]!="Draft" else {}
    return page(request,"case",progress=progress,release_preview=preview,u=user,cases=cases,row=row,s=s,events=events,alerts=alerts,
                amounts=values(s) if s else [],labels=labels(db) if user["role"]!="Broker" else [],
                required_tier=next_tier(s) if s and s["stage"]!="Draft" else 0)
