from collections import Counter
import re
from psycopg.types.json import Jsonb
from .db import DB,Row,require
from .records import event

def filtered(db:DB,q:Row) -> list[Row]:
    """@helper Fetch cases matching inclusive added dates and exact tag or capture reason. Return examples for authorized admin."""
    return db.execute("""select * from examples where added between coalesce(nullif(%s,'')::date,'-infinity')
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
    if f["op"]=="train":
        weights:dict[str,Counter[str]]={}
        for r in rows:
            case=r["data"]["case"]
            terms=re.findall(r"\w+",case["operations"].lower())
            weights.setdefault(r["outcome"],Counter()).update(terms)
        result["candidate"]=weights
    else:
        result["agreements"]=sum(r["data"]["review"]["advice"]==r["outcome"] for r in rows)
    db.execute("insert into samples(author,choices,result) values(%s,%s,%s)",(user["email"],selected,Jsonb(result)))
    event(db,user,"Offline "+f["op"],{"selection":selected,"result":result})
