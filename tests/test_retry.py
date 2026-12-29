from unittest.mock import Mock
from conftest import login,create

def test_retry(client,monkeypatch):
    """@main Force a policy timeout and recovery against a disposable case. Check audit events and no duplicate release."""
    from server.db import connect
    from server import worker
    login(client,0)
    cid=create(client)["cid"]
    fake=Mock(side_effect=[TimeoutError("no acknowledgement"),"policy receipt"])
    monkeypatch.setattr(worker,"deliver",fake)
    with connect() as db:
        db.execute("""insert into jobs(id,kind,cid,payload,due)
                      values(%s,'policy',%s,'{}','2000-01-01')""",(cid,cid))
    assert worker.attempt()
    with connect() as db:
        pending=db.execute("select *,due>now() delayed from jobs where id=%s",(cid,)).fetchone()
        assert pending["status"]=="pending" and pending["delayed"]
        db.execute("update jobs set due='2000-01-01' where id=%s",(cid,))
    assert worker.attempt()
    with connect() as db:
        result=db.execute("select * from jobs where id=%s",(cid,)).fetchone()
        assert result["attempts"]==2 and result["status"]=="confirmed"
        events=db.execute("select kind from events where cid=%s order by seq",(cid,)).fetchall()
        assert [r["kind"] for r in events]==["Draft saved","policy pending","policy confirmed"]
    assert fake.call_count==2
