from psycopg.types.json import Jsonb
from .db import DB,Row,require

def event(db:DB,user:Row,kind:str,details:Row,cid:str|None=None) -> None:
    """@helper Append an attributed copy of details for a case or admin action in the caller's transaction."""
    db.execute("insert into events(cid,actor,kind,snapshot) values(%s,%s,%s,%s)",
               (cid,user["email"],kind,Jsonb({"role":user["role"],"name":user["name"],**details})))

def visible(user:Row,row:Row) -> bool:
    """@helper Return whether a case row is in scope for a session user. Restrict drafts to their broker."""
    role=user["role"]
    s=row["body"]
    if role=="Broker":
        return bool(row["broker"]==user["email"])
    if s["stage"]=="Draft":
        return False
    if role in ("Auditor","Assistant"):
        return role=="Auditor" or bool(s.get("flagged"))
    if role=="Underwriter":
        return bool(row["owner_email"]==user["email"])
    return role in s.get("tiers",[])

def get_case(db:DB,user:Row,cid:str,lock:bool=False) -> Row:
    """@helper Fetch a scoped case by ID with optional exclusive update lock. Deny missing and forbidden IDs identically."""
    sql="select * from cases where id=%s"
    row=db.execute(sql+" for update" if lock else sql,(cid,)).fetchone()
    if not row or not visible(user,row):
        require(False,"Submission unavailable",404)
        raise AssertionError
    return row

def save(db:DB,user:Row,row:Row,kind:str) -> None:
    """@helper Save a locked case, increment its version and append a point-in-time event. No separate commit."""
    db.execute("update cases set body=%s, owner_email=%s, assistant_email=%s,version=version+1 where id=%s",
               (Jsonb(row["body"]),row["owner_email"],row.get("assistant_email"),row["id"]))
    event(db,user,kind,{"case":row["body"],"assigned":row["owner_email"],
                        "assigned_assistant":row.get("assistant_email")},row["id"])
