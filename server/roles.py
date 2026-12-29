from .db import DB,Row,require

def assign(db:DB) -> str:
    """@helper Allocate the next active standard reviewer in one transaction. Fail when no staff can accept work."""
    users=db.execute("select email from people where role='Underwriter' and active order by email").fetchall()
    require(users,"No available underwriter",409)
    count=db.execute("""insert into counters values('rotation',1) on conflict(id)
                        do update set amount=counters.amount+1 returning amount""").fetchone()
    assert count
    return str(users[(count["amount"]-1)%len(users)]["email"])

def alert(db:DB,row:Row,target:str,message:str) -> None:
    """@helper Add unread events for an assigned reviewer or active staff tier. No delivery outside the database."""
    db.execute("""insert into alerts(cid,email,message) select %s,email,%s from people where active
                  and (email=%s or role=%s)""",(row["id"],message,target,target))

def labels(db:DB) -> list[str]:
    """@helper List unique labels from submitted cases for the internal picker. No arguments beyond the database."""
    return [r["tag"] for r in db.execute("select distinct jsonb_array_elements_text(body->'labels') tag from cases order by 1")]
