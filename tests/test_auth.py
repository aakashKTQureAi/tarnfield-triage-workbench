import re
from uuid import uuid4
from conftest import login

def test_access(client):
    """@main Verify one-time signup, staff access, suspension, invalid origins and logout in the test client."""
    assert client.post("/",data={"op":"login"},headers={"origin":"https://outside.invalid"}).status_code==403
    address=uuid4().hex+"@example.test"
    login(client,6)
    fields=dict(email=address,role="Auditor",name="Test auditor",op="invite")
    page=client.post("/",data=fields)
    assert page.status_code==200
    assert client.post("/",data=fields).status_code==409
    from server.db import connect
    with connect() as db:
        fields["invite"]=db.execute("select invite from people where email=%s",(address,)).fetchone()["invite"]
    fields.update(op="login",phone="+12025550199")
    form=client.post("/",data=fields)
    codes=dict(re.findall('name="(challenge|code|check)"[^>]*?value="([^"]+)"',form.text))
    codes.update(op="verify_login")
    assert "Incorrect" in client.post("/",data={**codes,"check":"wrong"}).text
    assert "approval" in client.post("/",data=codes).text
    assert client.post("/",data=codes).status_code==410
    assert client.post("/",data=dict(op="login",email=address,phone=fields["phone"])).status_code==403
    assert client.post("/",data=dict(op="staff",active="yes",email=address,role="Auditor")).status_code==200
    assert client.post("/",data=dict(op="login",email=address,phone=fields["phone"])).status_code==200
    assert "Sign in" in client.post("/",data=dict(op="logout")).text
    assert client.post("/",data=dict(op="staff",email=address,role="Admin")).status_code==403

def test_broker_signup(client):
    """@main Reject a role injection during broker verification. Return nothing on a successful client check."""
    address=uuid4().hex+"@example.test"
    form=client.post("/",data=dict(email=address,role="Admin",phone="+12025550188",name="Visitor",op="login"))
    codes=dict(re.findall('name="(challenge|code|check)"[^>]*?value="([^"]+)"',form.text))
    result=client.post("/",data={**codes,"op":"verify_login"})
    assert "Prepare a submission" in result.text and "Staff access" not in result.text
