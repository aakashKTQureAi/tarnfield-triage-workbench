"""Exercise live analytics scope, stage counts and drill-downs against the test database."""
import re

import pytest
from psycopg.types.json import Jsonb

from conftest import login


@pytest.fixture
def recorded_cases():
    """@helper Add reporting snapshots and clean them up after the test."""
    from server.db import connect,uid
    cases=[("Waiting case","Action needed",2,True,False),("Review case","Under review",7,False,False),
           ("Private decision","Decision made",2,True,False),("Released case","Decision made",7,False,True),
           ("Archived case","Archived",2,True,True),("Draft-only case","Draft",None,False,False)]
    ids=[uid() for _ in cases]
    with connect() as db:
        for cid,(name,stage,owner,flagged,sent) in zip(ids,cases):
            actor=f"user{owner}@example.test" if owner else None
            review=dict(actor=actor,tier="Underwriter",time="2027-01-01T00:00:00",choice="Decline",
                        terms={},files=[],reason="Synthetic fixture",destination="")
            body=dict(name=name,stage=stage,tiers=["Senior"] if flagged else [],flagged=flagged,
                      sent="released" if sent else "",files=[],total=0,level=0,exception=False,contact_info={},
                      reviews=[review] if stage=="Decision made" else [],review_needed=stage=="Action needed")
            db.execute("insert into cases (id,broker,owner_email,body) values (%s,%s,%s,%s)",
                       (cid,"user0@example.test",f"user{owner}@example.test" if owner else None,Jsonb(body)))
    yield ids
    with connect() as db:
        db.execute("delete from cases where id=any(%s)",(ids,))


def test_analytics_stage_totals(recorded_cases):
    """@main Verify exact totals, distinct brokers, stage precedence and assignment across recorded cases."""
    from server.analytics import summarize
    from server.db import connect
    with connect() as db:
        rows=db.execute("select * from cases where id=any(%s)",(recorded_cases,)).fetchall()
        summary=summarize(db,rows,"active")
        empty=summarize(db,[],"all")
        invalid=summarize(db,rows,"invalid")
    assert [summary[k] for k in ("submitted","active","archived","brokers")]==[5,3,1,1]
    assert [r["count"] for r in summary["stages"]]==[1,1,1,1,1]
    assert summary["assignments"]==[{"name":"A. Reed","counts":[1,0,1,0,1]},{"name":"Kim Wells","counts":[0,1,0,1,0]}]
    assert {r["name"] for r in summary["drilldown"]["cases"]}=={"Waiting case","Review case","Private decision"}
    assert empty["submitted"]==0 and empty["drilldown"]["cases"]==[]
    assert invalid["drilldown"] is None


@pytest.mark.parametrize("role,scope,shows_review,shows_waiting",[
    (6,"Across the portal",True,True),(1,"Cases in your review scope",False,True),
    (7,"Cases in your review scope",True,False),(3,"Cases in your review scope",False,True),
])
def test_analytics_uses_role_scope(client,recorded_cases,role,scope,shows_review,shows_waiting):
    """@main Verify dashboard totals reconcile with drill-down rows and use the normal case permissions."""
    login(client,role)
    response=client.get("/?analytics=1&case_filter=all")
    assert response.status_code==200 and scope in response.text
    page=response.text
    section=re.search(r'<article id="analytics-cases".*?</article>',page,re.S)
    assert section and "Sample data" not in page
    listed=section.group(0)
    total=re.search(r"<h2>Submissions</h2><strong>(\d+)</strong>",page)
    assert total and int(total.group(1))==listed.count('<th scope="row">')
    assert ("Review case" in listed) is shows_review
    assert ("Waiting case" in listed) is shows_waiting
    assert "Draft-only case" not in listed
    assert ("<td>Waiting for broker</td><td>A. Reed</td>" in listed) is shows_waiting


@pytest.mark.parametrize("role",[0,5])
def test_case_analytics_hidden(client,role):
    """@main Ensure broker and auditor requests cannot open the staff dashboard."""
    login(client,role)
    page=client.get("/?analytics=1&case_filter=all").text
    assert "Case analytics" not in page and 'id="analytics-cases"' not in page


def test_staff_queue_all_only_exposes_team_metadata(client,recorded_cases):
    """@main Verify a second underwriter's case appears only as metadata and stays inaccessible."""
    login(client,2)
    foreign=recorded_cases[1]
    mine=client.get("/?analytics=1").text
    assert 'aria-current="page">Assigned to me' in mine and foreign not in mine
    team=client.get("/?analytics=1&queue=all&queue_stage=under-review").text
    queue=team.split('id="staff-case-queue"',1)[1].split("</article>",1)[0]
    assert 'aria-current="page">All' in queue
    assert foreign in queue and f"?case={foreign}" not in queue
    assert "Review case" not in queue and "Kim Wells" in queue
    assert recorded_cases[0] not in queue and recorded_cases[5] not in queue
    assert client.get(f"/?case={foreign}").status_code==404


def test_assistant_queue_separates_owned_and_unassigned(client,recorded_cases):
    """@main Verify a personally assigned case is in Mine while unassigned flags stay in All."""
    from server.db import connect
    owned,unassigned=recorded_cases[0],recorded_cases[2]
    with connect() as db:
        db.execute("update cases set assistant_email=%s where id=%s",("user1@example.test",owned))
    login(client,1)
    mine=client.get("/?analytics=1").text
    queue=mine.split('id="staff-case-queue"',1)[1].split("</article>",1)[0]
    assert owned in queue and unassigned not in queue
    team=client.get("/?analytics=1&queue=all").text
    queue=team.split('id="staff-case-queue"',1)[1].split("</article>",1)[0]
    assert owned in queue and unassigned in queue
