"""Capture submitted staff edits against the server-held draft within the case transaction."""
from datetime import datetime,timezone
from psycopg.types.json import Jsonb
from .db import DB,Row,require,uid


def capture_staff_changes(db:DB,user:Row,row:Row,f:Row) -> None:
    """@helper Compare a submitted form with its draft. Store an unreviewed example if any applicable field changed."""
    s=row["body"]
    draft=s.get("staff_draft") or {}
    op=f["op"]
    original=draft.get("fields",{}).get(op)
    if f.get("revision")=="yes" or original is None:
        return
    require(f.get("staff_draft_id")==draft["id"],"The staff draft changed. Reload before saving.",409)
    keys:tuple[str,...]=("note",)
    if op=="decision":
        keys=("choice","reason","source")
        if f["choice"]=="Quote":
            keys+=("coverage","premium","limits","deductible","conditions")
        if f["choice"]!=s["advice"]:
            require(s["advice"]=="Abstain" or f["reason"]!=original["reason"],
                    "Explain in your own words what you verified and why you chose a different disposition.",422)
    before={key:original.get(key,"") for key in keys}
    after={key:f.get(key,"") for key in keys}
    changes={key:{"before":before[key],"after":after[key],
                  "kind":"Edited" if before[key] and after[key] else "Added" if after[key] else "Removed"}
             for key in keys if before[key]!=after[key]}
    if not changes:
        return
    review={"task":op,"actor":user["email"],"role":user["role"],"time":datetime.now(timezone.utc).isoformat(),
            "draft":draft["id"],"model":draft["model"],"provider":draft["provider"],"prompt_version":draft["prompt_version"],
            "evidence":draft["evidence"],"original":before,"submitted":after,"changes":changes}
    data=Jsonb({"review":review,"case":{"files":[d for d in s["files"] if not d.get("old")]}})
    db.execute("insert into examples(id,cid,reason,outcome,data,tags) values(%s,%s,%s,%s,%s,%s)",
               (uid(),row["id"],"Staff draft edits",f.get("choice",op),data,s["labels"]))
