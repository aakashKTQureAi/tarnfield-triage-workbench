"""Verify persisted assistant rotation and notification targeting."""

from server.roles import notify_assistant


def test_assistant_rotation_and_reply_keep_owner(client):
    """@main Rotate across active assistants, then retain an existing owner and audit it."""
    from server.db import connect,uid
    from server.records import save
    from psycopg.types.json import Jsonb

    with connect() as db, db.transaction(force_rollback=True):
        db.execute("update people set role='Assistant' where email='user8@example.test'")
        db.execute("delete from counters where id='assistant-rotation'")
        actor={"name":"Demo broker","email":"user0@example.test","role":"Broker"}
        rows=[]
        for _ in range(3):
            row={"id":uid(),"body":{"stage":"Under review"},"owner_email":"user2@example.test"}
            db.execute("insert into cases(id,broker,body) values(%s,%s,%s)",(row["id"],actor["email"],Jsonb(row["body"])))
            notify_assistant(db,row,"Evidence review required")
            save(db,actor,row,"Assigned")
            rows.append(row)
        assert [r["assistant_email"] for r in rows]==["user1@example.test","user8@example.test","user1@example.test"]
        first=rows[0]
        notify_assistant(db,first,"Broker replied")
        emails=db.execute("select distinct email from alerts where cid=%s",(first["id"],)).fetchall()
        assert emails==[{"email":"user1@example.test"}]
        stored=db.execute("select assistant_email from cases where id=%s",(first["id"],)).fetchone()
        history=db.execute("select snapshot->>'assigned_assistant' as owner from events where cid=%s",(first["id"],)).fetchone()
        assert stored and history and stored["assistant_email"]==history["owner"]==first["assistant_email"]

        db.execute("update people set active=false where role='Assistant'")
        new_row={"id":uid(),"body":{"stage":"Under review"},"owner_email":None}
        notify_assistant(db,new_row,"No available assistant")
        assert new_row["assistant_email"] is None
