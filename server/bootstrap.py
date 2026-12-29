"""Create the first verified administrator only from a trusted operator shell before opening a hosted deployment."""
import os
from .auth import email_of
from .db import LOCAL,connect,initialize,require

def bootstrap() -> None:
    """@main Seed one admin from operator-supplied identity settings. Refuse an occupied database or demo runtime."""
    require(not LOCAL and os.environ.get("DATABASE_URL"))
    email=email_of(os.environ["ADMIN_EMAIL"])
    phone=os.environ["ADMIN_PHONE"]
    require(phone.startswith("+") and phone[1:].isdigit())
    initialize()
    with connect() as db:
        db.execute("lock table people in exclusive mode")
        require(not db.execute("select 1 from people limit 1").fetchone(),"Database already initialized",409)
        db.execute("""insert into people(name,email,phone,role,active)
              values(%s,%s,%s,'Admin',true)""",(os.environ["ADMIN_NAME"],email,phone))

if __name__=="__main__":
    bootstrap()
