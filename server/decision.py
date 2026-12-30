from datetime import datetime,timezone
from .db import DB,Row,require
from .advice import TIERS,next_tier,advise
from .documents import attach
from .records import save
from .roles import alert
from .examples import capture
from .staff_drafts import prepare_staff_draft
from .staff_feedback import capture_staff_changes
from .precedent_review import compare_precedents

def decide(db:DB,user:Row,row:Row,f:Row,files:list[tuple[str,bytes]]) -> None:
    """@main Enforce authority on a scoped locked case. Append one immutable review and route it without releasing it."""
    s=row["body"]
    level=s["level"]
    revising=f.get("revision")=="yes"
    require(not s["review_needed"] and user["role"]==TIERS[level])
    if revising:
        require(s["stage"]=="Decision made" and "sent" not in s,"Only unsent decisions can be revised",409)
        require(s["reviews"][-1]["actor"]==user["email"])
        require(f.get("choice")==s["reviews"][-1]["choice"],"Keep the recorded disposition when revising terms",422)
    else:
        require(s["stage"]=="Under review")
    choice=f.get("choice","")
    require(choice in ("Quote","Decline","Refer") and f.get("reason"),"Choose a disposition and explain it",422)
    target=max(next_tier(s),level+1)
    if choice=="Refer":
        require(target<3,"No higher tier",422)
        require(db.execute("select 1 from people where role=%s and active",(TIERS[target],)).fetchone(),"No active reviewer",409)
    else:
        require(level>=next_tier(s),"Mandatory referral required",409)
    terms={}
    if choice=="Quote":
        terms={k:f.get(k,"") for k in ("coverage","premium","limits","deductible","conditions")}
        require(all(terms.values()),"Complete quote terms. Enter None where inapplicable.",422)
        for field in ("premium","limits","deductible"):
            if terms[field][:1].isdigit():
                terms[field]="$"+terms[field]
    capture_staff_changes(db,user,row,f)
    attach(db,user,row,files)
    review={"actor":user["email"],"tier":user["role"],"time":datetime.now(timezone.utc).isoformat(),
            "choice":choice,"reason":f["reason"],"terms":terms,"advice":s["advice"],"evidence":f.get("source",""),
            "files":[d["id"] for d in s["files"]],"destination":TIERS[target] if choice=="Refer" else ""}
    if revising:
        review["supersedes"]=len(s["reviews"])
    s["reviews"].append(review)
    capture(db,row,review,f)
    if choice=="Refer":
        s["level"]=target
        s["tiers"].append(TIERS[target])
        alert(db,row,TIERS[target],"Referral awaiting your review")
        advise(s)
        compare_precedents(db,row,user["email"])
        prepare_staff_draft(s,user["email"])
    else:
        s.pop("staff_draft",None)
        s["stage"]="Decision made"
    save(db,user,row,"Decision revised" if revising else choice)
