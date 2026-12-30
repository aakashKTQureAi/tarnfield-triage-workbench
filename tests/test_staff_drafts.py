"""Verify prefill, manual fallback and review curation through normal portal actions."""
from conftest import create,login


def test_staff_draft_lifecycle(client,monkeypatch):
    """@main Submit synthetic evidence, edit both staff forms, and reserve the case. Assert stored provenance and access."""
    from server.db import connect
    from server import assessment,staff_drafts

    def suggestion(*args):
        """@helper Return fixed narrative fields for the test model call."""
        return dict(finding="Claims history is missing.",question="Can you send the claims report?",rationale="Checked the supplied schedule.")

    def signals(*args):
        """@helper Return synthetic assessment data that leaves an evidence gap."""
        return dict(confidence=0.9,fit=None,flags=["Sample warning"],reasons=["Sample source"])

    monkeypatch.setattr(assessment,"score",signals)
    monkeypatch.setattr(staff_drafts,"generate",suggestion)
    login(client,0)
    submission=create(client,"2000000")
    cid=submission["cid"]
    assert client.post("/",data=submission).status_code==200
    with connect() as db:
        row=db.execute("select * from cases where id=%s",(cid,)).fetchone()
    assert "Can you send the claims report?" not in client.get("/?case="+cid).text
    login(client,1)
    staff_page=client.get("/?case="+cid).text
    assert "Can you send the claims report?" in staff_page
    assert '<article class="ai-panel">' in staff_page and '<h2>AI advisory</h2>' in staff_page
    assert "Includes flags from the model and evidence checks." in staff_page
    assert '<details class="assessment-details">' in staff_page and "Sample source" in staff_page
    fields=dict(cid=cid,version=2,staff_draft_id=row["body"]["staff_draft"]["id"])
    finding=dict(**fields,op="verify",note="Claims history unavailable; noted for underwriter.")
    assert client.post("/",data={**finding,"staff_draft_id":"different"}).status_code==409
    assert client.post("/",data=finding).status_code==200
    assert client.post("/",data=finding).status_code==409

    login(client,int(row["owner_email"][4]))
    assert "Checked the supplied schedule." in client.get("/?case="+cid).text
    with connect() as db:
        draft=db.execute("select body from cases where id=%s",(cid,)).fetchone()["body"]["staff_draft"]
    decision=dict(cid=cid,version=3,staff_draft_id=draft["id"],op="decision",choice="Decline",
                  reason="Confirmed occupancy with the broker.",source="")
    assert client.post("/",data=decision).status_code==200
    with connect() as db:
        rows=db.execute("select * from examples where cid=%s and reason='Staff draft edits'",(cid,)).fetchall()
    assistant=next(r for r in rows if r["outcome"]=="verify")
    underwriter=next(r for r in rows if r["outcome"]=="Decline")
    assert assistant["data"]["review"]["original"]["note"]=="Claims history is missing."
    assert underwriter["data"]["review"]["changes"]["source"]["kind"]=="Removed"
    login(client,0)
    assert "Confirmed occupancy with the broker." not in client.get("/?case="+cid).text
    login(client,6)
    for row in rows:
        review=dict(op="moderate",example=row["id"],tags="",status="Approved")
        assert client.post("/",data={**review,"holdout":"yes"} if row==assistant else review).status_code==200
    assert client.post("/",data=dict(op="train",selected=underwriter["id"])).status_code==409
    assert "staff_field_changes" in client.post("/",data=dict(op="evaluate",selected=assistant["id"])).text
