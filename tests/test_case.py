import pytest
from conftest import create,login

def test_handoff(client):
    """@main Exercise ownership, assignment, replies, referral and private release via an isolated client. Assert durable results."""
    from server.db import connect
    login(client,0)
    draft=create(client)
    cid=draft["cid"]
    submitted=client.post("/",data=draft)
    assert submitted.status_code==200
    assert "Underwriting assistant review" in submitted.text
    assert 'aria-label="In progress"' in submitted.text
    assert 'class="sidebar-status" data-stage="Under review">Under review' in submitted.text
    assert 'class="sidebar-count"' in submitted.text
    assert f'href="/?case={cid}" class="active" aria-current="page"' in submitted.text
    assert client.post("/",data=draft).status_code==409
    with connect() as db:
        row=db.execute("select * from cases where id=%s",(cid,)).fetchone()
        doc=row['body']['files'][0]['id']
        owner=int(row['owner_email'][4])
        assert row['assistant_email']=='user1@example.test'
    login(client,8)
    assert client.get("/?case="+cid).status_code==404
    assert client.get("/evidence/"+doc).status_code==404
    login(client,1)
    assert client.post("/",data=dict(cid=cid,version=2,op="decision",choice="Decline")).status_code==403
    assert client.post("/",data=dict(cid=cid,version=2,op="ask",note="Claims?")).status_code==200
    login(client,8)
    assert "Underwriting requested details · "+cid not in client.get("/").text
    login(client,0)
    assert "Underwriting requested details · "+cid in client.get("/").text
    opened=client.get("/?case="+cid).text
    assert "Underwriting requested details · "+cid not in opened and "Broker reply" in opened
    assert client.post("/",data=dict(cid=cid,version=3,op="reply",note="Report unavailable")).status_code==200
    with connect() as db:
        row=db.execute("select assistant_email from cases where id=%s",(cid,)).fetchone()
        assert row and row["assistant_email"]=="user1@example.test"
    login(client,1)
    assert client.post("/",data=dict(cid=cid,version=5,op="verify",note="Verified with broker")).status_code==200
    login(client,owner)
    review=dict(op="decision",choice="Quote",cid=cid,version=6,reason="checked",coverage="Building",premium="500",
                limits="12M",deductible="200",conditions="None")
    assert client.post("/",data=review).status_code==409
    assert client.post("/",data={**review,"choice":"Refer"}).status_code==200
    login(client,3)
    assert client.post("/",data={**review,"version":7}).status_code==200
    assert "<dt>Premium</dt><dd>$500</dd>" in client.get("/?case="+cid).text
    login(client,0)
    assert "Your submission outcome is available · "+cid not in client.get("/").text
    screen=client.get("/?case="+cid).text
    assert "Premium" not in screen and "Guideline fit" not in screen
    login(client,3)
    revision={**review,"revision":"yes","version":8,"premium":"650"}
    assert client.post("/",data=revision).status_code==200
    assert client.post("/",data=revision).status_code==409
    release=dict(op="send",message="Premium: $999",cid=cid,version=9)
    assert client.post("/",data=release).status_code==200
    assert client.post("/",data=release).status_code==409
    assert client.post("/",data={**revision,"version":10}).status_code==409
    login(client,0)
    assert "Your submission outcome is available · "+cid in client.get("/").text
    released=client.get("/?case="+cid).text
    assert "Complete · Outcome released" in released
    assert 'aria-label="Decisions"' in released
    assert "Premium: $650" in released and "Premium: $999" not in released
    assert "Your submission outcome is available · "+cid not in client.get("/").text
    login(client,5)
    assert client.get("/evidence/"+doc).content.startswith(b"PK")
    history=client.get("/?case="+cid).text
    assert "Released to broker" in history and "Decision revised" in history
