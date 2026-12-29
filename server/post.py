from fastapi import Request
from fastapi.responses import RedirectResponse,Response
from .auth import current,begin
from .verify import verify
from .views import page
from .db import LOCAL,Row,require,connect
from .actions import action

def post(request:Request,f:Row,files:list[tuple[str,bytes]],selected:list[str]) -> Response:
    """@main Process parsed form fields, documents and selection in a transaction. Rotate sessions on successful login."""
    with connect() as db:
        old=request.cookies.get("session","")
        if f.get("op")=="login":
            return page(request,"login",**begin(db,f))
        if f.get("op")=="verify_login":
            token,message=verify(db,f)
            if not token:
                return page(request,"login",notice=message)
            db.execute("delete from sessions where token=%s",(old,))
            response=RedirectResponse("/",303)
            response.set_cookie("session",token,httponly=True,samesite="strict",secure=not LOCAL,max_age=28800)
            return response
        if f.get("op")=="logout":
            db.execute("delete from sessions where token=%s",(old,))
            response=RedirectResponse("/",303)
            response.delete_cookie("session")
            return response
        user=current(db,old)
        require(user)
        try:
            target=action(db,user,f,files,selected)
        except KeyError as exc:
            from fastapi import HTTPException
            raise HTTPException(422,"Required form fields missing") from exc
        return RedirectResponse(target,303)
