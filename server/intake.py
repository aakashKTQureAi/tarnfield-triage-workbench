import json
from datetime import date
from .db import Row,require

FIELDS="name coverage start category agency address locations operations building contents limits aggregate exposure contact notes whatsapp additional trade carrier preferred".split()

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
    s["additional_buildings"]=[]
    if s["coverage"]!="General liability":
        s["additional_buildings"]=building_rows(json.loads(f["building_rows"])) if "building_rows" in f else schedule(s["additional"])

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
        extra=sum(x["building"]+x["contents"] for x in s.get("additional_buildings",[]))
        s["total"]=entered+dollars(s.get("contents",""))+extra

def schedule(text:str) -> list[Row]:
    """@helper Validate optional additional building rows. Return normalized locations and values or a row-specific error."""
    buildings=[]
    for i,line in enumerate(text.splitlines(),1):
        if not line.strip():
            continue
        parts=[p.strip() for p in line.split("|")]
        if len(parts)==3:
            parts.append("")
        require(len(parts)==4 and all(parts[:2]) and dollars(parts[2]) and (not parts[3] or dollars(parts[3])),
                f"Additional building {i} needs address | use | value | contents (blank if none)",422)
        buildings.append({"address":parts[0],"use":parts[1],"building":dollars(parts[2]),"contents":dollars(parts[3])})
    return buildings

def building_rows(rows:list[list[str]]) -> list[Row]:
    """@helper Convert separate address, use and value fields into insured buildings. Skip empty rows and reject partial rows."""
    buildings=[]
    for index, fields in enumerate(rows,1):
        address,use,value,contents=(str(field).strip() for field in fields)
        if not any((address,use,value,contents)):
            continue
        require(address and use and dollars(value) and (not contents or dollars(contents)),
                f"Complete the address, use and valid dollar amounts for additional building {index}",422)
        buildings.append(dict(address=address,use=use,building=dollars(value),contents=dollars(contents)))
    return buildings
