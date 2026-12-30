import os
from .auth import email_of
from .db import DB,Row,ROLES,uid,require,reviewer_mode
from .records import event
from .messages import mail

def staff_change(db:DB,user:Row,f:Row) -> str:
    """@main Process admin invites, permission changes and suspensions. Revoke stale sessions and return a status."""
    require(user["role"]=="Admin" and not reviewer_mode(),"Staff account changes are unavailable in the reviewer workspace.")
    address=email_of(f["email"])
    role=f["role"]
    require(role in ROLES[1:] and address!=user["email"])
    if f["op"]=="invite":
        token=uid()
        require(f.get("name"),"Name required",422)
        result=db.execute("""insert into people(email,name,role,invite,expires)
          values(%s,%s,%s,%s,now()+interval '48 hours') on conflict do nothing""",(address,f["name"],role,token))
        require(result.rowcount,"Already registered or invited",409)
        mail(address,"Join Tarnfield",os.getenv("BASE_URL","")+"/?join="+token)
    else:
        result=db.execute("""update people set role=%s,active=%s where email=%s and role!='Broker'
                      and invite is null and phone is not null""",(role,f.get("active")=="yes",address))
        require(result.rowcount,"Complete signup first",409)
        db.execute("delete from sessions where email=%s",(address,))
        db.execute("update challenges set attempts=5 where email=%s",(address,))
    event(db,user,f["op"],{"staff":address,"assigned_role":role,"active":f.get("active")=="yes"})
    return "Staff access updated"
