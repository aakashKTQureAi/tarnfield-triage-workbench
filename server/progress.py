"""Resolve the recorded case owner and the team or account expected to act next."""
from .advice import TIERS
from .db import DB, Row

def case_progress(db:DB,row:Row) -> Row:
    """@helper Derive owner name and next action from a submitted case. Return display context without changing state."""
    state=row["body"]
    owner=db.execute("select name from people where email=%s",(row["owner_email"],)).fetchone()
    assistant=None
    if row.get("assistant_email"):
        assistant=db.execute("select name from people where email=%s",(row["assistant_email"],)).fetchone()
    name=owner["name"] if owner else "Unassigned"
    if state.get("sent"):
        pending="Complete · Outcome released"
    elif state["stage"]=="Decision made":
        actor=db.execute("select name from people where email=%s",(state["reviews"][-1]["actor"],)).fetchone()
        pending="Release by "+(actor["name"] if actor else "the deciding reviewer")
    elif state["stage"]=="Action needed":
        pending="Broker reply"
    elif state.get("review_needed"):
        pending="Underwriting assistant review"
    elif state["level"]>0:
        pending=TIERS[state["level"]]+" review"
    else:
        pending="Underwriter review"
    return {"owner":name,"pending":pending,"assistant":assistant["name"] if assistant else None}
