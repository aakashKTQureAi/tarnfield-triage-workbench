from .analysis import score
from .advice import advise
from .db import Row
from .facts import recent
from .intake import values
from os import getenv

def assess(s:Row,*,allow_ai:bool=True) -> None:
    """@main Recompute warnings and independent signals from active evidence. Optionally skip model calls for fixture setup."""
    docs=[d for d in s["files"] if not d.get("old") and d["role"]=="Broker"]
    warnings=[]
    if not any(recent(d["facts"]) for d in docs):
        warnings.append("Missing, incomplete or stale claims history. Request five years issued within 90 days.")
    if s.get("confirmed") and s["stage"]!="Draft" and any(v["amount"]!=s["confirmed"] for v in values(s) if v["file"] in s.get("replies",[])):
        warnings.append("A revised document differs from the confirmed building value. Verify with the broker.")
    for d in docs:
        f=d["facts"]
        if f["unreadable"]:
            warnings.append(d["name"]+" · Verify unreadable fields against the original.")
        if f["fire"]:
            warnings.append(d["name"]+" · Prior fire. Ask for repair evidence.")
        warnings.extend(d["name"]+" · "+flag for flag in f.get("flags",[]))
    s["exception"]=s.get("exception_requested",False) or any(d["facts"]["exception"] for d in docs)
    ai=score(s,docs) if allow_ai and docs and s.get("contact_info") else {}
    provider="OpenRouter" if getenv("AI_PROVIDER") == "openrouter" else "OpenAI"
    s["mode"]=f"{provider} + checks" if ai else "Local checks"
    s["confidence"]=ai.get("confidence")
    s["assessment_ai_configuration_version"]=s.get("ai_configuration_version",0) if ai else None
    s["assessment_guide_version"]=s.get("underwriting_guide",{}).get("id") if ai else None
    fit=ai.get("fit")
    s["reasons"]=ai.get("reasons",[])
    if ai:
        warnings.extend(ai["flags"])
    if ai and (s["confidence"]<=0.98 or fit is None) or not ai and any(d["facts"].get("ai") for d in docs) and s.get("contact_info"):
        warnings.append("Verify uncertain evidence or guide applicability.")
    s["fit"]=None if warnings else fit
    if s["fit"] is not None and 0.3<=s["fit"]<=0.8:
        warnings.append("Verify uncertain guide fit with the reviewer.")
    s["warnings"]=list(dict.fromkeys(warnings))
    s["flagged"]=bool(warnings or s.get("flagged"))
    s["review_needed"]=bool(warnings)
    advise(s)
