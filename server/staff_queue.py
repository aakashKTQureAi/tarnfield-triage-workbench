"""Build privacy-limited, role-specific staff queue rows."""
from .analytics import ACTIVE,STAGES,stage_key
from .db import DB,Row


def case_queue(db:DB,user:Row,visible_cases:list[Row],tab:str,stage_filter:str) -> Row:
    """@main Return the selected queue and stage filter plus rows with authorized case links."""
    tab="all" if tab=="all" else "mine"
    filters={"active":"Active cases",**STAGES}
    selected=stage_filter if stage_filter in filters else ""
    allowed={case["id"]:case["body"].get("name") for case in visible_cases}
    rows=visible_cases
    assistant=user["role"]=="Assistant"
    if tab=="all" and not assistant:
        rows=db.execute("""select id,owner_email,assistant_email,
            jsonb_build_object('stage',body->>'stage','sent',body->>'sent') as body
            from cases where body->>'stage'<>'Draft' order by created desc,id desc""").fetchall()
    owners={r["email"]:r["name"] for r in db.execute("select email,name from people where role!='Broker'")}
    assignment="assistant_email" if assistant else "owner_email"
    results=[]
    for row in rows:
        if row["body"]["stage"]=="Draft" or (tab=="mine" and row.get(assignment)!=user["email"]):
            continue
        stage=stage_key(row["body"])
        if selected and selected!=stage and (selected!="active" or stage not in ACTIVE):
            continue
        results.append(dict(id=row["id"],name=allowed.get(row["id"]),stage=STAGES[stage],underwriter=owners.get(row["owner_email"]),
                            assistant=owners.get(row.get("assistant_email")),can_open=row["id"] in allowed))
    return dict(tab=tab,stage=selected,filters=filters,rows=results)
