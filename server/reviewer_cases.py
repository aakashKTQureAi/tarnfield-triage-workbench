"""Preload original synthetic cases once in a reviewer workspace."""
from datetime import date,timedelta
from psycopg.types.json import Jsonb
from .cases import draft
from .clarify import clarify
from .db import connect,reviewer_identity,reviewer_mode
from .reviewer_documents import evidence_packet
from .reviewer_scenarios import SCENARIOS


def seed_reviewer_cases() -> None:
    """@main Create missing starter cases and evidence without making AI calls. Preserve reviewer changes on restart."""
    if not reviewer_mode():
        return
    today=date.today()
    with connect() as db:
        db.execute("select pg_advisory_xact_lock(24611,1)")
        broker=db.execute("select * from people where email=%s",(reviewer_identity("Broker"),)).fetchone()
        assistant=db.execute("select * from people where email=%s",(reviewer_identity("Assistant"),)).fetchone()
        assert broker and assistant
        for s in SCENARIOS:
            cid=f"TF-DEMO-{s.number:02}"
            body=dict(stage="Draft",pre_existing=True,files=[],labels=[],reviews=[],dialog=[],tiers=[],level=0,total=0)
            inserted=db.execute("""insert into cases(id,broker,body) values(%s,%s,%s) on conflict do nothing
                returning id""",(cid,broker["email"],Jsonb(body))).fetchone()
            if not inserted:
                continue
            row=dict(id=cid,broker=broker["email"],owner_email=None,body=body)
            fields=dict(op="draft",name=s.name,coverage=s.coverage,operations=s.operations,
                        address=s.site,locations=s.site,agency="Elm Insurance (synthetic)",category="New business",
                        start=(today+timedelta(days=30)).isoformat(),building=str(s.building) if s.building else "",
                        limits="1000000" if s.exposure else "",aggregate="2000000" if s.exposure else "",
                        exposure=s.exposure,whatsapp="yes")
            draft(db,broker,fields,evidence_packet(s,today),row,allow_ai=False)
            if s.application_value:
                continue
            draft(db,broker,{**fields,"op":"submit"},[],row,allow_ai=False)
            if s.stale_claims:
                clarify(db,assistant,row,{"op":"ask","note":
                    "Please upload current five-year loss runs and evidence of repairs after the oven fire."},[])
