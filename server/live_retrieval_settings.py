"""Store the administrator's choice for live precedent retrieval."""
from .db import DB,Row,require
from .records import event


def hybrid_disabled(db:DB) -> bool:
    """@helper Return whether the administrator has paused live vector searches."""
    row=db.execute("select hybrid_disabled from live_retrieval_settings where singleton").fetchone()
    return bool(row and row["hybrid_disabled"])


def change_live_retrieval(db:DB,user:Row,f:Row) -> str:
    """@main Set keyword-only or automatic hybrid mode as an admin. Audit changes and return the settings URL."""
    require(user["role"]=="Admin")
    mode=f.get("search_mode","")
    require(mode in ("keyword","automatic"),"Choose a live search mode.",422)
    disabled=mode=="keyword"
    changed=db.execute("""update live_retrieval_settings set hybrid_disabled=%s
        where singleton and hybrid_disabled is distinct from %s returning singleton""",(disabled,disabled)).fetchone()
    if changed:
        event(db,user,"Live precedent search changed",{"mode":mode})
    return "/?dataset=1&view=search#live-retrieval-settings"
