from datetime import date
from .db import Row,require

FIELDS="name coverage start category agency address locations operations building contents limits aggregate exposure contact notes whatsapp".split()

def dollars(value:str) -> int:
    """@helper Convert a whole-dollar field to a bounded integer. Missing or invalid values return zero."""
    raw=value.replace(",","").replace("$","").strip()
    return int(raw) if raw.isdecimal() and len(raw)<=13 else 0

def details(s:Row,f:Row) -> None:
    """@helper Validate draft basics and copy only broker-editable fields into case state. Raise on malformed data."""
    require(f.get("name") and f.get("coverage") in ("Property","General liability","Both"),"Enter business and coverage",422)
    try:
        date.fromisoformat(f.get("start",""))
    except ValueError:
        require(False,"Enter a valid requested start date",422)
    s.update({k:f.get(k,"") for k in FIELDS})
    s["exception_requested"]=f.get("exception_requested")=="yes"

def values(s:Row) -> list[Row]:
    """@helper Return active sourced building amounts from the broker files in a case."""
    return [dict(v,file=d["name"]) for d in s["files"] if not d.get("old") and d["role"]=="Broker" for v in d["facts"]["values"]]

def validate(s:Row,f:Row) -> None:
    """@helper Require submission data, preserving confirmed choices. Reject unresolved conflicts or missing fields."""
    fields=["agency","address","locations","operations","whatsapp"]
    if s["coverage"]!="Property":
        fields+=["limits","aggregate","exposure"]
    require(all(s.get(k) for k in fields),"Complete all broker, business and applicable coverage fields",422)
    s["total"]=0
    if s["coverage"]!="General liability":
        amounts={v["amount"] for v in values(s)}
        entered=dollars(s["building"])
        require(entered,"Provide the insured building value in whole dollars",422)
        require(not s.get("contents","") or dollars(s.get("contents","")),"Use whole dollars for contents",422)
        if amounts and amounts!={entered}:
            require(f.get("confirmed")==str(entered),"Confirm the correct building value after reviewing both sources",422)
        s["confirmed"]=entered
        s["total"]=entered+dollars(s.get("contents",""))
