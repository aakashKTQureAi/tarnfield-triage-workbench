"""Summarize persisted submissions after applying the workspace visibility rules."""
from collections import Counter,defaultdict
from .db import DB,Row

STAGES={"waiting":"Waiting for broker","under-review":"Under review","awaiting-release":"Awaiting release",
        "released":"Released","archived":"Archived"}
ACTIVE={"waiting","under-review","awaiting-release"}


def stage_key(body:Row) -> str:
    """@helper Map a stored submitted case to exactly one reporting stage. Archive takes precedence."""
    if body["stage"]=="Archived":
        return "archived"
    if body.get("sent"):
        return "released"
    return {"Action needed":"waiting","Decision made":"awaiting-release"}.get(body["stage"],"under-review")


def summarize(db:DB,cases:list[Row],selected:str) -> Row:
    """@main Count scoped submissions, stages, owners and brokers. Return optional matching case rows."""
    owners={r["email"]:r["name"] for r in db.execute("select email,name from people where role!='Broker'")}
    totals:Counter[str]=Counter()
    assignments:dict[str|None,Counter[str]]=defaultdict(Counter)
    brokers=set()
    matching=[]
    filters={"all":"Submissions","active":"Active cases",**STAGES}
    for case in cases:
        body=case["body"]
        if body["stage"]=="Draft":
            continue
        stage=stage_key(body)
        owner=case["owner_email"]
        totals[stage]+=1
        assignments[owner][stage]+=1
        brokers.add(case["broker"])
        if selected in ("all",stage) or selected=="active" and stage in ACTIVE:
            matching.append({"id":case["id"],"name":body["name"],"stage":STAGES[stage],"assignee":owners.get(owner)})
    rows=[{"name":owners.get(owner,"Unassigned"),"counts":[counts[key] for key in STAGES]}
          for owner,counts in assignments.items()]
    return {"submitted":sum(totals.values()),"active":sum(totals[key] for key in ACTIVE),
            "archived":totals["archived"],"brokers":len(brokers),
            "stages":[{"key":key,"label":label,"count":totals[key]} for key,label in STAGES.items()],
            "assignments":sorted(rows,key=lambda row:str(row["name"]).casefold()),
            "drilldown":{"key":selected,"label":filters[selected],"cases":matching} if selected in filters else None}
