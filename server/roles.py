from .db import DB,Row,require

def assign(db:DB) -> str:
    """@helper Allocate the next active standard reviewer in one transaction. Fail when no staff can accept work."""
    owner=rotate(db,"Underwriter","rotation")
    require(owner,"No available underwriter",409)
    assert owner is not None
    return owner

def rotate(db:DB,role:str,counter:str) -> str|None:
    """@helper Advance a role's rotation and return an active account email, or None when no account is available."""
    users=db.execute("select email from people where role=%s and active order by email",(role,)).fetchall()
    if not users:
        return None
    count=db.execute("""insert into counters values(%s,1) on conflict(id)
                        do update set amount=counters.amount+1 returning amount""",(counter,)).fetchone()
    assert count
    return str(users[(count["amount"]-1)%len(users)]["email"])

def notify_assistant(db:DB,row:Row,message:str) -> None:
    """@helper Assign an unowned review by round robin and notify its owner, or the shared queue if unassigned."""
    if not row.get("assistant_email"):
        row["assistant_email"]=rotate(db,"Assistant","assistant-rotation")
    alert(db,row,row["assistant_email"] or "Assistant",message)

def alert(db:DB,row:Row,target:str,message:str) -> None:
    """@helper Add unread events for an assigned reviewer or active staff tier. No delivery outside the database."""
    db.execute("""insert into alerts(cid,email,message) select %s,email,%s from people where active
                  and (email=%s or role=%s)""",(row["id"],message,target,target))

def labels(db:DB) -> list[str]:
    """@helper List unique labels from submitted cases for the internal picker. No arguments beyond the database."""
    return [r["tag"] for r in db.execute("select distinct jsonb_array_elements_text(body->'labels') tag from cases order by 1")]
