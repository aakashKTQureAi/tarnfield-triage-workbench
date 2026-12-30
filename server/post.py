from fastapi import Request
from fastapi.responses import RedirectResponse,Response
from .auth import begin
from .verify import verify
from .views import page
from .db import LOCAL,Row,require,connect,reviewer_mode
from .reviewer_credentials import digest,grant_review_access
from .reviewer_session import choose_role,current_user
from .actions import action

def post(request:Request,f:Row,files:list[tuple[str,bytes]],selected:list[str]) -> Response:
    """@main Process parsed form fields, documents and selection in a transaction. Rotate sessions on successful login."""
    with connect() as db:
        old=request.cookies.get("session","")
        if reviewer_mode():
            if f["op"]=="reviewer_login":
                token,status=grant_review_access(db,request.client.host if request.client else "unknown",f)
                if not token:
                    response=page(request,"login",notice="Check the reviewer credentials or try again later.")
                    response.status_code=status
                    return response
                response=RedirectResponse("/",303)
                response.set_cookie("reviewer_access",token,httponly=True,samesite="strict",secure=not LOCAL,max_age=28800)
                return response
            if f["op"]=="reviewer_role":
                return choose_role(db,request,f.get("role",""),f.get("return_case",""))
            require(f["op"] not in ("login","verify_login"),"Use the reviewer login")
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
            if reviewer_mode():
                db.execute("delete from reviewer_access where token=%s",(digest(request.cookies.get("reviewer_access","")),))
                response.delete_cookie("reviewer_access")
            return response
        user=current_user(db,request)
        require(user)
        try:
            target=action(db,user,f,files,selected)
        except KeyError as exc:
            from fastapi import HTTPException
            raise HTTPException(422,"Required form fields missing") from exc
        return RedirectResponse(target,303)
