from uuid import uuid4
from psycopg.types.json import Jsonb
from .db import DB,Row,require
from .intake import details,validate
from .documents import attach
from .records import event,save
from .assessment import assess
from .precedent_review import compare_precedents
from .roles import assign,alert,notify_assistant

def draft(db:DB,user:Row,f:Row,files:list[tuple[str,bytes]],row:Row|None=None,*,allow_ai:bool=True) -> str:
    """@main Save or submit an owned draft. Optionally skip AI for fixture setup. Return its stable case identifier."""
    require(user['role']=='Broker')
    if not row:
        cid="TF-"+uuid4().hex[:12].upper()
        s:Row={"stage":"Draft","files":[],"labels":[],"reviews":[],"dialog":[],"tiers":[],"level":0,"total":0}
        db.execute("insert into cases(id,broker,body) values(%s,%s,%s)",(cid,user["email"],Jsonb(s)))
        row={"id":cid,"body":s,"broker":user["email"],"owner_email":None}
    s=row["body"]
    require(s["stage"]=="Draft" and row["broker"]==user["email"])
    details(s,f)
    attach(db,user,row,files,allow_ai=allow_ai,refresh_guide=True)
    assess(s,allow_ai=allow_ai)
    if f["op"]=="submit":
        require(not files,"Save new documents for review before submitting",409)
        validate(s,f)
        s["contact_info"]={k:user[k] for k in ("name","email","phone")}
        assess(s,allow_ai=allow_ai)
        s["original_advice"]=s["advice"]
        if allow_ai:
            compare_precedents(db,row,user["email"])
        if s["mode"]!="Local checks" and not s.get("precedent_comparison"):
            from .analysis import explain
            explain(s,user["email"])
        row["owner_email"]=assign(db)
        s["stage"]="Under review"
        if allow_ai:
            from .staff_drafts import prepare_staff_draft
            prepare_staff_draft(s,user["email"])
        event(db,user,"Submitted",{"case":s},row["id"])
        alert(db,row,row["owner_email"],"New submission assigned")
        if s["review_needed"]:
            notify_assistant(db,row,"Evidence review required")
        save(db,user,row,"Assigned")
    else:
        save(db,user,row,"Draft saved")
    return str(row["id"])
