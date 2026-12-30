"""Keep role switching confined to a validated reviewer session."""
from fastapi import Request
from fastapi.responses import RedirectResponse
from .auth import current
from .db import DB,LOCAL,ROLES,Row,require,reviewer_identity,reviewer_mode,uid
from .reviewer_credentials import access_tag,digest


def get_reviewer_access(db:DB,request:Request) -> Row:
    """@helper Resolve an unexpired reviewer access cookie issued with the current credential."""
    token=request.cookies.get("reviewer_access","")
    if not token:
        return {}
    return db.execute("""select token,expires from reviewer_access where token=%s and credential=%s
        and expires>now()""",(digest(token),access_tag())).fetchone() or {}


def current_user(db:DB,request:Request) -> Row:
    """@helper Resolve the regular session or require its originating reviewer session in sandbox mode."""
    token=request.cookies.get("session","")
    if reviewer_mode():
        access=get_reviewer_access(db,request)
        if not access or not db.execute("select 1 from sessions where token=%s and reviewer_access_token=%s",
                                        (token,access["token"])).fetchone():
            return {}
    return current(db,token)


def choose_role(db:DB,request:Request,role:str) -> RedirectResponse:
    """@main Switch to a fixed demo identity and rotate the role session without granting general role escalation."""
    access=get_reviewer_access(db,request)
    require(access and role in ROLES)
    email=reviewer_identity(role)
    require(db.execute("select 1 from people where email=%s and role=%s and active",(email,role)).fetchone())
    token=uid()
    db.execute("delete from sessions where token=%s and reviewer_access_token=%s",
               (request.cookies.get("session",""),access["token"]))
    db.execute("insert into sessions(token,email,expires,reviewer_access_token) values(%s,%s,%s,%s)",
               (token,email,access["expires"],access["token"]))
    response=RedirectResponse("/",303)
    response.set_cookie("session",token,httponly=True,samesite="strict",secure=not LOCAL,max_age=28800)
    return response
