"""Check administrative staff controls and session invalidation using isolated accounts."""
from uuid import uuid4
from conftest import login
from server.db import connect
from test_reviewer import reviewer


def test_shared_staff_are_protected(reviewer):
    """@main Check the reviewer page and deny a direct attempt to revoke a shared account."""
    client,credentials=reviewer
    client.post("/",data=credentials)
    page=client.post("/",data=dict(op="reviewer_role",role="Admin")).text
    assert "Practice revoking access" in page and "data-access=" not in page
    change=dict(op="staff",email="reviewer-1@tarnfield.test",role="Assistant")
    assert client.post("/",data=change).status_code==403


def test_revoke_and_restore_staff(client):
    """@main Create disposable staff, revoke a valid session and pending challenge, then restore access."""
    login(client,6)
    name=uuid4().hex
    contact=dict(email=name+"@example.test",phone="+12025550147")
    change=dict(op="staff",email=contact["email"],role="Auditor")
    with connect() as db:
        db.execute("insert into people(email,name,phone,role,active) values(%s,%s,%s,'Auditor',true)",
                   (contact["email"],name,contact["phone"]))
    assert 'data-access="revoke"' in client.get("/").text
    assert client.post("/",data={**change,"email":"user6@example.test"}).status_code==403
    with connect() as db:
        db.execute("insert into sessions(token,email,expires) values(%s,%s,now()+interval '1 hour')",
                   (name,contact["email"]))
    assert client.post("/",data=dict(op="login",**contact)).status_code==200
    assert 'data-access="grant"' in client.post("/",data=change).text
    with connect() as db:
        assert not db.execute("select 1 from sessions where token=%s",(name,)).fetchone()
        assert db.execute("select attempts from challenges where email=%s",(contact["email"],)).fetchone()["attempts"]==5
    assert client.post("/",data=dict(op="login",**contact)).status_code==403
    assert client.post("/",data={**change,"active":"yes"}).status_code==200
    assert client.post("/",data=dict(op="login",**contact)).status_code==200
