from fastapi.responses import Response
from .db import DB,Row,require
from .records import get_case

def document(db:DB,user:Row,did:str) -> Response:
    """@main Stream a stored evidence version by ID after case and role checks. Return 404 outside the caller's scope."""
    doc=db.execute("select * from documents where id=%s",(did,)).fetchone()
    require(doc,"Document unavailable",404)
    assert doc
    if doc["cid"]:
        if user["role"]=="Admin":
            require(db.execute("select 1 from examples where cid=%s",(doc["cid"],)).fetchone(),"Document unavailable",404)
        else:
            get_case(db,user,doc["cid"])
            require(user["role"]!="Broker" or doc["actor"]==user["email"],"Document unavailable",404)
    else:
        require(user["role"]=="Admin")
    mime=doc["mime"]
    inline=mime.startswith("image/") or mime=="application/pdf"
    disposition="inline" if inline else 'attachment; filename="evidence.xlsx"'
    return Response(bytes(doc["content"]),media_type=mime,headers={"Content-Disposition":disposition})
