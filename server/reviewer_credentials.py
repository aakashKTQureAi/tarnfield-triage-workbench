"""Check the hosted reviewer credential and throttle attempts before granting access."""
from datetime import datetime
from hashlib import sha256
from os import getenv
from secrets import compare_digest
from .db import DB,Row,uid


def digest(value:str) -> str:
    """@helper Hash a high-entropy reviewer token or password for storage and comparison."""
    return sha256(value.encode()).hexdigest()


def reviewer_config() -> tuple[str,str,datetime]:
    """@helper Read the reviewer username, password digest and timezone-aware access deadline."""
    email=getenv("REVIEWER_EMAIL","").strip().lower()
    password=getenv("REVIEWER_PASSWORD_SHA256","").strip().lower()
    until=datetime.fromisoformat(getenv("REVIEWER_ACCESS_UNTIL",""))
    if not email or len(password)!=64 or any(c not in "0123456789abcdef" for c in password) or until.tzinfo is None:
        raise ValueError("Configure reviewer email, SHA-256 credential and a dated access deadline")
    return email,password,until


def access_tag() -> str:
    """@helper Bind reviewer sessions to the current credential and expiry for rotation."""
    email,password,until=reviewer_config()
    return digest(email+":"+password+":"+until.isoformat())


def grant_review_access(db:DB,client:str,f:Row) -> tuple[str|None,int]:
    """@main Verify the shared reviewer login. Return an opaque session token or a failure status."""
    email,password,until=reviewer_config()
    count=db.execute("""insert into reviewer_login_attempts values(%s,1,now()+interval '15 minutes')
        on conflict(client) do update set attempts=case when reviewer_login_attempts.resets<=now() then 1
            else reviewer_login_attempts.attempts+1 end,
            resets=case when reviewer_login_attempts.resets<=now() then now()+interval '15 minutes'
                else reviewer_login_attempts.resets end
        returning attempts""",(client,)).fetchone()
    if count and count["attempts"]>12:
        return None,429
    valid=compare_digest(digest(f.get("email","").lower()),digest(email))
    valid=compare_digest(digest(f.get("password","")),password) and valid
    if not valid or datetime.now(until.tzinfo)>=until:
        return None,401
    token=uid()
    db.execute("delete from reviewer_access where expires<=now()")
    db.execute("insert into reviewer_access values(%s,%s,least(%s,now()+interval '8 hours'))",
               (digest(token),access_tag(),until))
    return token,303
