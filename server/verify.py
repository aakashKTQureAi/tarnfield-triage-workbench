from .db import DB,Row,uid,require

def verify(db:DB,f:Row) -> tuple[str,str]:
    """@main Consume a locked challenge and supplied codes. Return a new session and message or a retry/pending message."""
    row=db.execute("""select * from challenges where id=%s and attempts<5
                     and created>now()-interval '10 minutes' for update""",(f["challenge"],)).fetchone()
    require(row,"Code expired or already used",410)
    assert row
    email,p=row["email"],row["profile"]
    if f.get('code')!=row['code'] or (p and f.get('check')!=p['check']):
        db.execute("update challenges set attempts=attempts+1 where id=%s",(row['id'],))
        return "","Incorrect code. Try again."
    db.execute("update challenges set attempts=5 where id=%s",(row['id'],))
    if p and p["invite"]:
        result=db.execute("""update people set phone=%s,name=%s,invite=null,expires=null
          where email=%s and invite=%s and expires>now()""",(p['phone'],p['name'],email,p["invite"]))
        require(result.rowcount,"Invitation expired",410)
        return "","Signup complete. Awaiting administrator approval."
    if p:
        result=db.execute("""insert into people(email,name,phone,role,active) values(%s,%s,%s,'Broker',true)
                            on conflict do nothing""",(email,p['name'],p['phone']))
        require(result.rowcount,"Account already exists",409)
    token=uid()
    result=db.execute("""insert into sessions select %s,email,now()+interval '8 hours' from people
                       where email=%s and active""",(token,email))
    require(result.rowcount)
    return token,""
