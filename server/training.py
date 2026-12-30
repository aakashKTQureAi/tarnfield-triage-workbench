from collections import Counter
import re
from psycopg.types.json import Jsonb
from .db import DB,Row,require
from .records import event

def filtered(db:DB,q:Row) -> list[Row]:
    """@helper Fetch cases matching inclusive added dates and exact tag or capture reason. Return examples for authorized admin."""
    return db.execute("""select e.*, h.cid is not null as holdout from examples e
        left join evaluation_holdouts h on h.cid=e.cid
        where added between coalesce(nullif(%s,'')::date,'-infinity')
        and coalesce(nullif(%s,'')::date,'infinity') and
        (%s='' or %s=any(tags) or %s=any(string_to_array(reason,' · '))) order by added desc,id""",
        (q.get("start",""),q.get("end",""),*[q.get("category","")]*3)).fetchall()

def run(db:DB,user:Row,f:Row,selected:list[str]) -> None:
    """@main Recheck exact approved IDs, then evaluate recorded advice or fit a separate offline term-frequency baseline."""
    require(user["role"]=="Admin")
    db.execute("lock table examples in share mode")
    rows=[r for r in filtered(db,f) if r["id"] in selected and r['status']=="Approved"]
    require(rows and len(rows)==len(selected),"Selection changed or empty. Review again.",409)
    result:Row={"mode":f["op"],"cases":len(rows)}
    edits=[r for r in rows if r["reason"]=="Staff draft edits"]
    decisions=[r for r in rows if r["reason"]!="Staff draft edits"]
    if f["op"]=="train":
        require(not any(r["holdout"] for r in rows),"Held-out cases are reserved for evaluation.",409)
        if edits:
            result["staff_training_set"]=[r["id"] for r in edits]
        weights:dict[str,Counter[str]]={}
        for r in decisions:
            case=r["data"]["case"]
            terms=re.findall(r"\w+",case["operations"].lower())
            weights.setdefault(r["outcome"],Counter()).update(terms)
        result["candidate"]=weights
    else:
        result["agreements"]=sum(r["data"]["review"]["advice"]==r["outcome"] for r in decisions)
        if edits:
            result["staff_examples"]=len(edits)
            result["staff_field_changes"]=dict(Counter(
                field for row in edits for field in row["data"]["review"]["changes"]))
    db.execute("insert into samples(author,choices,result) values(%s,%s,%s)",(user["email"],selected,Jsonb(result)))
    event(db,user,"Offline "+f["op"],{"selection":selected,"result":result})
