"""Exercise the actual admin form and the versioned AI instruction composer."""

from conftest import login
from server import analysis,vision
from server.ai_configuration import DEFAULT_PROMPT,current_configuration
from server.ai_prompt import configured_prompt
from server.db import connect


def test_admin_publishes_prompt_and_scoped_skill(client,monkeypatch):
    """@main Verify default, admin authorization, revision conflicts, stage selection and reset."""
    with connect() as db:
        baseline=current_configuration(db)
    login(client,6)
    assert DEFAULT_PROMPT in client.get("/?ai_config=1").text
    marker="Keep material occupancy findings in one sentence."
    prompt={"op":"publish_ai_prompt","prompt":marker,"version":str(baseline["id"])}
    login(client,0)
    assert client.post("/",data=prompt).status_code==403
    assert "Publish prompt" not in client.get("/?ai_config=1").text
    login(client,6)
    page=client.post("/",data=prompt)
    assert page.status_code==200 and marker in page.text and DEFAULT_PROMPT in page.text
    with connect() as db:
        prior=current_configuration(db)["id"]
    assert client.post("/",data=prompt).status_code==409
    skill={"op":"publish_ai_skill","version":str(prior),"scope":"document","name":"Occupancy check",
           "instructions":"Identify the expressly documented occupancy type.","enabled":"yes"}
    assert client.post("/",data={**skill,"scope":"tools"}).status_code==422
    existing=next((s for s in baseline["settings"]["skills"] if s["name"]==skill["name"]),None)
    if existing:
        skill["skill_id"]=existing["id"]
    assert client.post("/",data=skill).status_code==200
    with connect() as db:
        active=current_configuration(db)
    stage=configured_prompt("Fixed workflow task","document",active["id"])
    assert "Fixed workflow task" in stage and marker in stage and skill["instructions"] in stage
    assert skill["instructions"] not in configured_prompt("Fixed task","staff",active["id"])
    assert skill["instructions"] not in configured_prompt("Fixed task","document",prior)

    calls=[]
    def provider(actor,instruction,inputs,schema):
        """@helper Capture outbound instruction text without making a provider request."""
        calls.append(instruction)
        if schema is analysis.Signals:
            return schema(confidence=.99,fit=.9,flags=[],reasons=[])
        return schema(amount=None,source="",history=False,years=0,issued="",fire=False,
                      unreadable=False,exception=False,notes="",confidence=.99,fit=None,flags=[])

    monkeypatch.setenv("AI_PROVIDER","openrouter")
    monkeypatch.setenv("ENABLE_AI","1")
    monkeypatch.setenv("OPENROUTER_API_KEY","fake-test-key")
    monkeypatch.setattr(vision,"infer_openrouter",provider)
    monkeypatch.setattr(analysis,"infer_openrouter",provider)
    vision.enrich("test@example.test",b"scan","image/png",[],{"values":[],"fire":False,
                  "exception":False,"unreadable":True},configuration_version=active["id"])
    analysis.score({"ai_configuration_version":active["id"]},[
        {"actor":"test@example.test","name":"Evidence","version":1,"facts":{"notes":"Synthetic test"}}])
    assert len(calls)==2 and all(marker in instruction for instruction in calls)
    assert skill["instructions"] in calls[0] and skill["instructions"] not in calls[1]
    saved=next(s for s in active["settings"]["skills"] if s["name"]==skill["name"])
    edit=client.get("/?ai_config=1&skill="+saved["id"])
    assert edit.status_code==200 and skill["instructions"] in edit.text
    assert client.post("/",data={**skill,"version":str(active["id"]),"skill_id":saved["id"],"enabled":""}).status_code==200
    with connect() as db:
        disabled=current_configuration(db)["id"]
    assert skill["instructions"] not in configured_prompt("Fixed task","document",disabled)
    reset=client.post("/",data={**prompt,"version":str(disabled),"prompt":""})
    assert reset.status_code==200 and DEFAULT_PROMPT in reset.text and marker not in reset.text
