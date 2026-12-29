import pytest,psycopg
from conftest import login,create

def test_history(client):
    """@main Prove originals and audit events reject database updates or deletion. Use disposable Postgres."""
    from server.db import connect
    login(client,0)
    cid=create(client)["cid"]
    for table in ["documents","events"]:
        for action in ["delete from ","update "]:
            with pytest.raises(psycopg.errors.RaiseException),connect() as db:
                query=action+table+(" set actor='x'" if action=="update " else "")+" where cid=%s"
                db.execute(query,(cid,))

def test_rotation(client):
    """@main Assert two consecutive new cases alternate reviewers and owners cannot read each other's cases."""
    from server.db import connect
    login(client,0)
    assigned=[]
    for amount in ("10000000","50000001"):
        form=create(client,amount)
        assert client.post("/",data=form).status_code==200
        with connect() as db:
            assigned.append(db.execute("select owner_email from cases where id=%s",(form["cid"],)).fetchone()["owner_email"])
    assert len(set(assigned))==2
    login(client,int(assigned[0][4]))
    assert client.get("/?case="+form["cid"]).status_code==404
