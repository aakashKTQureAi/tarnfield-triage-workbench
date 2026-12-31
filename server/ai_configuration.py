"""Store immutable versions of admin-managed AI instructions."""

from psycopg.types.json import Jsonb
from .db import DB,Row,require,uid
from .records import event

DEFAULT_PROMPT=(
    "You are Tarnfield’s underwriting assistant. Use the submitted evidence and applicable insurer guide. "
    "Cite the source for each material finding. Identify gaps and discrepancies, and be clear when evidence "
    "is insufficient. Write concise, plain-language advice for human review."
)

SCOPES={"all":"All AI steps","document":"Document verification","assessment":"Case assessment",
        "staff":"Staff drafts","comparison":"Precedent comparison","explanation":"Advisory explanation"}


def current_configuration(db:DB) -> Row:
    """@helper Read the latest configuration, falling back to built-in instructions."""
    return db.execute("select * from ai_configurations order by id desc limit 1").fetchone() or {
        "id":0,"settings":{"prompt":"","skills":[]},
    }


def edit_skill(skills:list[Row],f:Row) -> None:
    """@helper Validate a skill form and update the mutable settings copy for a new revision."""
    key=f.get("skill_id","")
    skill=next((item for item in skills if item["id"]==key),None)
    require(not key or skill is not None,"Skill unavailable",404)
    name,instructions=f.get("name","").strip(),f.get("instructions","").strip()
    scope=f.get("scope","")
    require(0<len(name)<=100 and 0<len(instructions)<=2000 and scope in SCOPES,"Check skill name, instructions and scope",422)
    require(skill is not None or len(skills)<20,"Keep at most 20 skills",422)
    data=dict(id=key or uid(),name=name,instructions=instructions,scope=scope,enabled=f.get("enabled")=="yes")
    if skill is None:
        skills.append(data)
    else:
        skill.update(data)


def publish_configuration(db:DB,user:Row,f:Row) -> str:
    """@main Publish a new admin prompt or skill revision after verifying authorization and version."""
    require(user["role"]=="Admin")
    db.execute("lock table ai_configurations in share row exclusive mode")
    current=current_configuration(db)
    require(f.get("version")==str(current["id"]),"AI configuration changed. Reload before publishing.",409)
    settings=current["settings"]
    if f["op"]=="publish_ai_prompt":
        prompt=f.get("prompt","").strip()
        require(len(prompt)<=6000,"Keep the system prompt within 6,000 characters",422)
        settings["prompt"]=prompt
    else:
        edit_skill(settings["skills"],f)
    require(sum(len(item["instructions"]) for item in settings["skills"] if item["enabled"])<=6000,
            "Keep enabled skills within 6,000 characters combined",422)
    saved=db.execute("insert into ai_configurations(actor,settings) values(%s,%s) returning id",
                     (user["email"],Jsonb(settings))).fetchone()
    assert saved is not None
    event(db,user,"AI configuration published",{"version":saved["id"],"operation":f["op"]})
    return "/?ai_config=1"
