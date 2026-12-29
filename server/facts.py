import re
from datetime import date
from .db import Row

def facts(lines:list[str]) -> Row:
    """@helper Parse referenced text into provisional building values, loss history and flags. Return facts without guessing gaps."""
    text="\n".join(lines).lower()
    values=[]
    for line in lines:
        for match in re.finditer(r"(?:building (?:value|limit)|insured value|building coverage)\s*[:=$ -]*([\d,.]+)\s*(million|m\b|k\b)?",line,re.I):
            try:
                amount=round(float(match[1].replace(",",""))*{"million":1e6,"m":1e6,"k":1e3,"":1}[(match[2] or "").lower()])
                if 0<amount<10**13:
                    values.append({"amount":amount,"source":line.split(":")[0][:80]})
            except (ValueError,OverflowError):
                continue
    history=bool(re.search(r"claims history|loss runs?|claims report",text))
    five=bool(re.search(r"\b(?:five|5)[ -]years?",text))
    issued=re.search(r"(?:issued|report date|as of)\s*[: -]*(\d{4}-\d\d-\d\d)",text)
    return {"values":values[:50],"history":history,"years":5 if five and history else 0,
        "issued":issued[1] if issued and history else "", "unreadable":len(text.strip())<12,
        "fire":bool(re.search(r"prior fire|fire loss",text) and not re.search(r"repaired|remediated",text)),
        "exception":"guide exception" in text,"notes":text[:4000]}

def recent(f:Row) -> bool:
    """@helper Return true for five-year history issued 0–90 days ago. Invalid dates count as missing evidence."""
    try:
        return f["years"]>=5 and 0<=(date.today()-date.fromisoformat(f["issued"])).days<=90
    except (ValueError,KeyError,TypeError):
        return False
