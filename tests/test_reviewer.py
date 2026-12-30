"""Exercise the hosted reviewer workflow in its own synthetic schema."""
from datetime import datetime,timedelta,timezone
import os

import pytest
from conftest import create
from server.db import connect,initialize
from server.reviewer_credentials import digest


@pytest.fixture
def reviewer(client,monkeypatch):
    """@helper Configure sandbox credentials against the disposable test database only."""
    password="synthetic-reviewer-secret-for-the-test"
    monkeypatch.setenv("REVIEWER_DEMO","1")
    monkeypatch.setenv("REVIEWER_DATABASE_URL",os.environ["TEST_DATABASE_URL"])
    monkeypatch.setenv("REVIEWER_EMAIL","reviewer@example.test")
    monkeypatch.setenv("REVIEWER_PASSWORD_SHA256",digest(password))
    monkeypatch.setenv("REVIEWER_ACCESS_UNTIL",(datetime.now(timezone.utc)+timedelta(days=30)).isoformat())
    initialize()
    with connect() as db:
        assert db.execute("select current_schema() as schema").fetchone()["schema"]=="tarnfield_review"
        db.execute("delete from reviewer_login_attempts where client='testclient'")
    client.cookies.clear()
    yield client,dict(op="reviewer_login",email="reviewer@example.test",password=password)
    client.cookies.clear()


def test_reviewer_role_switch_and_quote_flow(reviewer):
    """@main Sign in once, follow the same submission across demo roles and verify sandbox release."""
    client,credentials=reviewer
    assert 'name="password"' in client.get("/").text
    assert client.post("/",data=dict(op="reviewer_role",role="Admin")).status_code==403
    assert "Choose a demo role" in client.post("/",data=credentials).text
    assert client.post("/",data=dict(op="reviewer_role",role="Broker")).status_code==200
    report=create(client,"2000000")
    cid=report["cid"]
    assert client.post("/",data=report).status_code==200
    assert client.post("/",data=dict(op="reviewer_role",role="Assistant",return_case=cid)).url.params["case"]==cid
    assert client.post("/",data=dict(op="verify",cid=cid,version=2,note="Demo review")).status_code==200
    assert client.post("/",data=dict(op="reviewer_role",role="Underwriter",return_case=cid)).url.params["case"]==cid
    assert client.post("/",data=dict(op="decision",cid=cid,version=3,choice="Decline",reason="Evidence needed")).status_code==200
    assert client.post("/",data=dict(op="send",cid=cid,version=4)).status_code==200
    assert "Read-only history" in client.post("/",data=dict(op="reviewer_role",role="Auditor",return_case=cid)).text
    assert "Staff access" in client.post("/",data=dict(op="reviewer_role",role="Admin")).text
    assert client.post("/",data=dict(op="invite",email="outside@example.test",role="Underwriter")).status_code==403
    assert 'name="password"' in client.post("/",data={"op":"logout"}).text


def test_reviewer_credentials_rotate_and_throttle(reviewer,monkeypatch):
    """@main Reject invalid login, rate-limit repeated attempts, and revoke role access on credential rotation."""
    client,credentials=reviewer
    assert client.post("/",data=dict(op="login",email="user0@example.test",phone="+12025550140")).status_code==403
    assert client.post("/",data=credentials).status_code==200
    assert client.post("/",data=dict(op="reviewer_role",role="Admin")).status_code==200
    monkeypatch.setenv("REVIEWER_PASSWORD_SHA256",digest("rotated-synthetic-credential"))
    assert 'name="password"' in client.get("/").text
    assert client.post("/",data=dict(op="reviewer_role",role="Admin")).status_code==403
    for _ in range(11):
        assert client.post("/",data=credentials).status_code==401
    assert client.post("/",data=credentials).status_code==429


def test_preexisting_cases_seed_once(reviewer,monkeypatch):
    """@main Verify the six starter cases, evidence bytes, role filtering and repeat startup behavior."""
    from server import assessment,documents
    from server.db import connect
    from server.extract import read_pages
    from server.reviewer_cases import seed_reviewer_cases

    def no_ai(*args):
        """@helper Fail if fixture creation attempts to call a model."""
        raise AssertionError("Pre-existing cases must use local checks")

    monkeypatch.setattr(assessment,"score",no_ai)
    monkeypatch.setattr(documents,"enrich",no_ai)
    seed_reviewer_cases()
    seed_reviewer_cases()
    with connect() as db:
        rows=db.execute("select id,body from cases where id like 'TF-DEMO-%' order by id").fetchall()
        files=db.execute("select id,cid,filename,content from documents where cid like 'TF-DEMO-%'").fetchall()
    assert len(rows)==6 and all(r["body"]["pre_existing"] for r in rows)
    assert len(files)==19 and rows[3]["body"]["stage"]=="Draft" and rows[4]["body"]["stage"]=="Action needed"
    assert rows[2]["body"]["advice"]=="Refer" and rows[5]["body"]["exception"]
    assert rows[5]["body"]["advice"]=="Refer"
    assert {v["name"] for v in rows[0]["body"]["files"]}=={"Broker application.pdf","Risk schedule.xlsx","Loss runs.xlsx"}
    pdfs=[d for d in files if d["filename"].endswith(".pdf")]
    assert len(pdfs)==6 and all("SYNTHETIC BROKER PACKET" in read_pages(d["content"])[1][0] for d in pdfs)
    client,credentials=reviewer
    application=next(d for d in pdfs if d["cid"]=="TF-DEMO-01")
    url="/evidence/"+application["id"]
    assert client.get(url).status_code==403
    client.post("/",data=credentials)
    page=client.post("/",data=dict(op="reviewer_role",role="Broker"))
    assert "Pre-existing cases" in page.text
    assert client.get(url).content==application["content"]
