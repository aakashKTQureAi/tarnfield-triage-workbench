import asyncio
from .db import connect
from .jobs import deliver
from .records import event

def attempt() -> bool:
    """@main Lock one due job. Append success or retry metadata without replaying release. Return whether work was found."""
    with connect() as db:
        job=db.execute("""select * from jobs where status='pending' and due<=now()
                        order by due limit 1 for update skip locked""").fetchone()
        if not job:
            return False
        try:
            receipt=deliver(job)
            status="confirmed"
        except Exception as exc:
            receipt=type(exc).__name__
            status="pending"
        db.execute("""update jobs set status=%s,receipt=%s,attempts=attempts+1,
                    due=now()+interval '30 seconds'*least(120, power(2,least(attempts,7))) where id=%s""",
                    (status,receipt,job["id"]))
        event(db,{"email":"system","role":"System","name":"Delivery service"},job["kind"]+" "+status,
              {"receipt":receipt},job["cid"])
        return True

async def worker() -> None:
    """@helper Run durable deliveries until cancelled. Recover from transient database outages. No inputs or return."""
    while True:
        try:
            busy=await asyncio.to_thread(attempt)
            await asyncio.sleep(0.1 if busy else 3)
        except Exception:
            await asyncio.sleep(10)
