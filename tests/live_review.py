"""Run three broker-to-audit workflows with isolated PostgreSQL and live OpenRouter assessments."""
from datetime import date
import os
import re
import pytest
from conftest import login
from server.db import connect
from server.samples import workbook

@pytest.mark.parametrize("sample,total,tier", [
    ("Review a conflict", 3_000_000, None),
    ("Senior referral", 12_000_000, "Senior"),
    ("Complete evidence", 51_000_000, "CUO"),
])
def test_composite_review(client, monkeypatch, sample, total, tier):
    """@main Run a synthetic sample through live scoring, role handoffs and release. Reject missing AI results."""
    assert os.getenv("OPENROUTER_API_KEY"), "A local OpenRouter key is required for live review."
    monkeypatch.setenv("AI_PROVIDER","openrouter")
    monkeypatch.setenv("ENABLE_AI","1")
    broker_id=8 if tier=="CUO" else 0
    login(client,broker_id)
    cid=client.post("/",data=dict(op="sample",sample=sample)).url.params["case"]
    url="/?case="+cid

    def snapshot():
        """@helper Read the current test case from the isolated database. Fail on a missing row."""
        with connect() as db:
            return db.execute("select * from cases where id=%s",(cid,)).fetchone()

    def post(op,status=200,files=None,**fields):
        """@helper Submit one form as the active role with the current version. Assert status and return HTML."""
        current=snapshot()
        draft_id=current["body"].get("staff_draft",{}).get("id","")
        data=dict(cid=cid,version=current["version"],staff_draft_id=draft_id,op=op,**fields)
        response=client.post("/",data=data,files=files)
        assert response.status_code==status,response.text[:400]
        return response.text

    draft=snapshot()["body"]
    form={k:draft[k] for k in ("name","building","coverage","agency","start","address","locations","operations","whatsapp")}
    if tier=="CUO":
        form["contents"]="49000000"
    if not tier:
        assert "Confirm the correct building value" in post("submit",422,**form)
        form["confirmed"]=form["building"]
    post("submit",**form)
    row=snapshot()
    assert row["body"]["total"]==total
    issues=[]

    def require_ai(case):
        """@helper Validate persisted provider results on the supplied synthetic case and report score metadata."""
        assert case["mode"]=="OpenRouter + checks" and case["confidence"] is not None
        for warning in case["warnings"]:
            if not tier and re.search(r"mismatch|discrepanc|conflict",warning,re.I):
                issues.append(warning)
            if (tier or case.get("dialog")) and re.search(r"stale|outdated|expired",warning,re.I):
                issues.append(warning)
        print(sample,case["mode"],case["confidence"],case["fit"],case["warnings"],case["reasons"])

    require_ai(row["body"])
    if not tier:
        assert row["body"]["review_needed"]
        login(client,1)
        post("ask",note="Please supply claims history")
        login(client,broker_id)
        report=workbook([["Claims history","5 years"],["Issued",date.today().isoformat()],["Losses","None"]])
        post("reply",note="Report attached",files={"files":("history.xlsx",report)})
        require_ai(snapshot()["body"])
        assert snapshot()["body"]["review_needed"]
    if snapshot()["body"]["review_needed"]:
        login(client,1)
        post("verify",note="Report checked")
        assert snapshot()["owner_email"]==row["owner_email"]
    owner=int(row["owner_email"][4])
    login(client,owner)
    page=client.get(url).text
    if tier:
        assert f"Refer to {tier}" in page and "Mandatory referral" in page
        decision=snapshot()["body"].get("staff_draft",{}).get("fields",{}).get("decision")
        if decision:
            assert decision["reason"].endswith(f"Refer to {tier}.")
        assert "Mandatory referral required" in post("decision",409,choice="Decline",reason="Outside authority")
        post("decision",choice="Refer",reason="Exceeds authority")
        login(client,3 if tier=="Senior" else 4)
    result=post("decision",choice="Quote",reason="Private finding",coverage="Property",
                premium="12000",limits=str(total),deductible="5000",conditions="Synthetic")
    assert "Review before release" in result
    login(client,broker_id)
    assert "Awaiting release" in client.get(url).text
    login(client,{"Senior":3,"CUO":4}.get(tier,owner))
    post("send")
    login(client,broker_id)
    broker=client.get(url).text
    assert "Premium: $12000" in broker and "Private finding" not in broker
    login(client,5)
    audit=client.get(url).text
    assert all(label in audit for label in ("Submitted","Released to broker","Private finding"))
    if not tier:
        assert all(label in audit for label in ("Clarification requested","Reassessment","Evidence verified","history.xlsx"))
    assert not issues, issues
