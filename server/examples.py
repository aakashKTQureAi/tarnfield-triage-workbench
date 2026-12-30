from psycopg.types.json import Jsonb
from .db import DB,Row,require,uid
from .records import event,save
from .embedding_provider import configured_model
from .embedding_queue import enqueue

def capture(db:DB,row:Row,review:Row,f:Row) -> None:
    """@helper Save an abstention or contested recommendation with the original review snapshot. No automatic training."""
    s=row["body"]
    if review["advice"]=="Abstain":
        why="No recommendation"
    elif review["advice"]!=review["choice"]:
        why="Contested · Override"
    elif f.get("contest"):
        why="Contested"
    else:
        return
    from .analysis import generate,Explanation
    review["derived_feedback"]=generate(review["actor"],"Extract verified evidence and rationale for later evaluation. No new facts.",
                         {"original":review["reason"]},Explanation).get("summary","")
    db.execute("""insert into examples(id,cid,reason,outcome,data,tags) values(%s,%s,%s,%s,%s,%s)""",
               (uid(),row["id"],why,review["choice"],Jsonb({"review":review,"case":s}),s["labels"]))

def add_label(db:DB,user:Row,row:Row,tag:str) -> None:
    """@main Append a short internal label with attribution to a scoped case and associated dataset entries."""
    require(user["role"] in ("Assistant","Underwriter","Senior","CUO"))
    tags=row["body"]["labels"]
    require(0<len(tag)<=60 and tag not in tags,"Choose a new nonempty label",422)
    tags.append(tag)
    db.execute("update examples set tags=array_append(tags,%s) where cid=%s and not (%s=any(tags))",(tag,row["id"],tag))
    save(db,user,row,"Label added · "+tag)

def moderate(db:DB,user:Row,f:Row) -> None:
    """@main Save admin approval and category edits for one example. Preserve capture and immutable evidence."""
    require(user["role"]=="Admin" and f["status"] in ("Approved","Excluded","Unreviewed"))
    tags=[item.strip() for item in f["tags"].split(",") if item.strip()]
    if f.get("holdout"):
        db.execute("lock table examples in share row exclusive mode")
        example=db.execute("select cid from examples where id=%s",(f["example"],)).fetchone()
        cid=example and example["cid"]
        require(cid,"Choose a case-linked example",422)
        used=db.execute("""select 1 from samples s join examples e on e.id=any(s.choices)
                           where s.result->>'mode'='train' and e.cid=%s limit 1""",(cid,)).fetchone()
        require(not used,"This case was already selected for training.",409)
        db.execute("insert into evaluation_holdouts(cid,actor) values(%s,%s) on conflict do nothing",(cid,user["email"]))
    description=f.get("search_description")
    require(description is None or len(description)<=1000,"Keep the search description to 1,000 characters",422)
    db.execute("""update examples set status=%s,tags=%s,search_description=coalesce(%s,search_description)
                  where id=%s""",(f["status"],tags,description,f["example"]))
    model=configured_model()
    if model and f["status"]=="Approved":
        enqueue(db,model,f["example"])
    event(db,user,"Example reviewed",{"example":f["example"],"status":f["status"],"tags":tags,
                                      "holdout":bool(f.get("holdout"))})


def capture_released(db:DB,row:Row,decision:Row) -> None:
    """@helper Add an unreviewed example for a released decision unless its review is already in the dataset."""
    s=row["body"]
    db.execute("""insert into examples(id,cid,reason,outcome,data,tags)
        select %s,%s,'Released decision',%s,%s,%s
        where not exists (select 1 from examples where cid=%s and data->'review'->>'time'=%s)""",
        (uid(),row["id"],decision["choice"],Jsonb({"review":decision,"case":s}),s["labels"],row["id"],decision["time"]))
