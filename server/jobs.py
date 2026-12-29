import os
import httpx
from psycopg.types.json import Jsonb
from .db import DB,LOCAL,Row,require
from .messages import mail,mobile
from .records import save
from .roles import alert

def release(db:DB,user:Row,row:Row,message:str) -> None:
    """@main Release a reviewed message once and atomically enqueue a policy record. Require the final reviewer."""
    s=row["body"]
    require(message and s["stage"]=="Decision made" and "sent" not in s,"Release unavailable",409)
    decision=s["reviews"][-1]
    require(user["email"]==decision["actor"] and user["role"]==decision["tier"])
    s["sent"]=message
    payload={"case":row["id"],"outcome":decision["choice"],"reason":decision["reason"],"terms":decision["terms"]}
    db.execute("insert into jobs(id,kind,cid,payload) values(%s,'policy',%s,%s)",(row["id"],row["id"],Jsonb(payload)))
    alert(db,row,row["broker"],"Your submission outcome is available")
    save(db,user,row,"Released to broker")

def deliver(job:Row) -> str:
    """@helper Deliver a queued alert or read-before-create by case ID. Return a receipt. Raise on unconfirmed delivery."""
    if LOCAL:
        return "Simulated · "+job["kind"]
    payload=job["payload"]
    if job["kind"]!="policy":
        text="Action needed. Sign in to your submission at "+os.environ["BASE_URL"]+"/?case="+job["cid"]
        if job["kind"]=="email":
            mail(payload["email"],"Tarnfield · Action needed",text)
        else:
            mobile(payload["phone"],text,True)
        return "Provider accepted"
    endpoint=os.environ["POLICY_URL"].rstrip("/")
    with httpx.Client(headers={"Authorization":"Bearer "+os.environ["POLICY_TOKEN"]},timeout=8) as client:
        result=client.get(endpoint+"/"+job["cid"])
        if result.status_code==404:
            result=client.post(endpoint,json=payload,headers={"Idempotency-Key":job["id"]})
        result.raise_for_status()
        receipt=result.json()
        require(receipt.get("case")==job["cid"] and receipt.get("id"),"Unconfirmed policy result",502)
        return str(receipt["id"])
