from .db import DB,Row,require,uid
from .records import save
from .roles import alert,notify_assistant
from .assessment import assess
from .advice import advise
from .staff_drafts import prepare_staff_draft
from .staff_feedback import capture_staff_changes
from .precedent_review import compare_precedents
from .documents import attach
from psycopg.types.json import Jsonb

def clarify(db:DB,user:Row,row:Row,f:Row,files:list[tuple[str,bytes]]) -> None:
    """@main Append assistant requests, broker replies or findings to a locked case. Keep ownership and recheck evidence."""
    s=row["body"]
    op=f["op"]
    require(f.get("note"),"Enter a question, reply or finding",422)
    if op=="reply":
        require(user["email"]==row["broker"] and s["stage"]=="Action needed")
        attach(db,user,row,files,refresh_guide=True)
        s["replies"]=s.get("replies",[])+[name for name,_ in files]
        s["stage"]="Under review"
        s["dialog"].append({"kind":"Reply","note":f["note"]})
        save(db,user,row,"Broker reply")
        assess(s)
        s["review_needed"]=s["flagged"]=True
        s.pop("precedent_comparison",None)
        advise(s)
        prepare_staff_draft(s,user["email"])
        notify_assistant(db,row,"Broker replied. Recheck evidence.")
        save(db,user,row,"Reassessment")
        return
    require(user["role"]=="Assistant" and s["stage"]=="Under review" and s["review_needed"])
    capture_staff_changes(db,user,row,f)
    if op=="ask":
        s["stage"]="Action needed"
        s["dialog"].append({"kind":"Question","note":f["note"]})
        for channel in ("email","whatsapp"):
            db.execute("insert into jobs(id,kind,cid,payload) values(%s,%s,%s,%s)",
                       (uid(),channel,row["id"],Jsonb(s["contact_info"])))
        alert(db,row,row["broker"],"Action needed · Underwriting requested details")
        save(db,user,row,"Clarification requested")
    else:
        require(op=="verify")
        attach(db,user,row,files,refresh_guide=True)
        s["finding"]=f["note"]
        s["review_needed"]=False
        advise(s)
        compare_precedents(db,row,user["email"])
        prepare_staff_draft(s,user["email"])
        alert(db,row,row["owner_email"],"Assistant review complete")
        save(db,user,row,"Evidence verified")
