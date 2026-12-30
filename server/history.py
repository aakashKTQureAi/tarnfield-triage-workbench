from psycopg.types.json import Jsonb
from .db import DB,Row,require,uid
from .records import event
from .extract import read_pages
from .facts import facts

def historical(db:DB,user:Row,f:Row,files:list[tuple[str,bytes]]) -> None:
    """@main Import authorized insurer documents and historical decisions into unreviewed examples only."""
    require(user["role"]=="Admin" and f.get("authorized") and files)
    require(f.get("reason") and f.get("operations") and f.get("outcome") in ("Quote","Refer","Decline"),"Supply decision, operations and rationale",422)
    coverage=f.get("coverage","")
    require(coverage in ("","Property","General liability","Both"),"Choose supported coverage",422)
    refs=[]
    for filename,data in files:
        try:
            mime,lines=read_pages(data)
        except Exception:
            require(False,"Cannot read historical evidence",422)
            return
        did=uid()
        db.execute("insert into documents(id,actor,filename,mime,content,facts) values(%s,%s,%s,%s,%s,%s)",
                   (did,user["email"],filename,mime,data,Jsonb(facts(lines))))
        refs.append({"id":did,"name":filename})
    record={"case":{"operations":f["operations"],"coverage":coverage,"files":refs},
            "review":{"reason":f["reason"],"advice":f.get("prior","Unknown"),"source":user["email"]}}
    key=uid()
    db.execute("insert into examples(id,reason,outcome,data) values(%s,'Historical',%s,%s)",
               (key,f["outcome"],Jsonb(record)))
    event(db,user,"Historical example imported",{"id":key})
