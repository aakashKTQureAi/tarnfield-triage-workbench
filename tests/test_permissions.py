from conftest import login,create

def test_roles(client):
    """@main Verify case label attribution, scoped documents and denial of edits outside the current reviewer's role."""
    from server.db import connect
    login(client,0)
    form=create(client)
    cid=form["cid"]
    client.post("/",data=form)
    with connect() as db:
        r=db.execute("select * from cases where id=%s",(cid,)).fetchone()
    owner=int(r["owner_email"][4])
    f=dict(op="label",tag="Claims history",cid=cid,version=2)
    assert client.post("/",data=f).status_code==403
    login(client,5)
    assert client.post("/",data=f).status_code==403
    login(client,1)
    assert client.post("/",data=f).status_code==200
    login(client,owner)
    assert client.post("/",data=dict(op="verify",note="Override finding",cid=cid,version=3)).status_code==403
    assert client.post("/",data={**f,"tag":"Property","version":3}).status_code==200
    login(client,1)
    assert client.post("/",data=dict(op="verify",note="Manually verified",cid=cid,version=4)).status_code==200
    assert client.post("/",data=dict(op="decision",choice="Decline",reason="Invalid",cid=cid,version=5)).status_code==403
    login(client,0)
    html=client.get("/?case="+cid).text
    assert "Manually verified" not in html and "Internal labels" not in html
    login(client,owner)
    assert client.post("/",data=dict(op="decision",choice="Refer",reason="Outside limit",cid=cid,version=5)).status_code==200
    assert client.post("/",data=dict(op="decision",choice="Decline",reason="Rejected",cid=cid,version=6)).status_code==403
    login(client,3)
    assert client.post("/",data=dict(op="decision",choice="Decline",reason="Senior decision",cid=cid,version=6)).status_code==200
    login(client,owner)
    assert client.post("/",data=dict(op="send",message="Wrong reviewer",cid=cid,version=7)).status_code==403
