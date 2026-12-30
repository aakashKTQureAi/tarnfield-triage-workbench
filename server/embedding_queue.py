"""Maintain one durable embedding task per example and model version."""
import asyncio
from .db import DB,connect
from .embedding_provider import configured_model,embed


def enqueue(db:DB,model:str,example_id:str|None=None) -> None:
    """@helper Queue an eligible example or reconcile the approved corpus. Preserve unchanged vectors and retry state."""
    db.execute("""insert into precedent_embeddings(example_id,model,description)
        select id,%s,search_description from precedent_corpus
        where search_description<>'' and coverage in ('Property','General liability','Both')
          and (%s::text is null or id=%s)
        on conflict(example_id,model) do update
        set description=excluded.description,vector=null,attempts=0,due=now()
        where precedent_embeddings.description<>excluded.description""",(model,example_id,example_id))


def maintain_embeddings() -> bool:
    """@main Reconcile once per day and process one due task. Retry failures without blocking keyword search."""
    model=configured_model()
    if not model:
        return False
    with connect() as db:
        due=db.execute("""insert into embedding_reconciliation values(%s,now()+interval '1 day')
            on conflict(model) do update set next_due=excluded.next_due
            where embedding_reconciliation.next_due<=now() returning model""",(model,)).fetchone()
        if due:
            enqueue(db,model)
        task=db.execute("""select v.example_id,v.description from precedent_embeddings v
            join precedent_corpus e on e.id=v.example_id and e.search_description=v.description
            where v.model=%s and v.vector is null and v.due<=now()
            order by v.due,v.example_id limit 1 for update of v skip locked""",(model,)).fetchone()
        if not task:
            return False
        key=(task["example_id"],model)
        try:
            vector=embed(task["description"],model)
        except Exception:
            db.execute("""update precedent_embeddings set attempts=attempts+1,
                due=now()+interval '1 minute'*power(2,least(attempts,10))
                where example_id=%s and model=%s""",key)
        else:
            db.execute("update precedent_embeddings set vector=%s where example_id=%s and model=%s",(vector,*key))
        return True


async def embedding_worker() -> None:
    """@main Process queued embeddings independently of broker delivery. Back off after database errors."""
    while True:
        try:
            worked=await asyncio.to_thread(maintain_embeddings)
            await asyncio.sleep(1 if worked else 5)
        except Exception:
            await asyncio.sleep(15)
