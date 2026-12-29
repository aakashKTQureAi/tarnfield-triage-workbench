from .db import Row

TIERS=["Underwriter","Senior","CUO"]

def next_tier(s:Row) -> int:
    """@helper Return the required tier index from total insured value and confirmed exception, inclusive at each ceiling."""
    return 2 if s["total"]>50000000 else int(s["total"]>10000000 or s["exception"])

def advise(s:Row) -> None:
    """@helper Set advisory disposition and reasons for this snapshot. Human approval and authority stay independent."""
    s["summary"]=""
    if s["review_needed"]:
        choice,reason="Abstain","Evidence needs verification."
    elif next_tier(s)>s["level"]:
        choice,reason="Refer","Guide exception or insured value exceeds authority."
    elif s.get("fit") is None:
        choice,reason="Abstain","No reliable guideline signal. Human judgment required."
    elif s["fit"]>0.8:
        choice,reason="Quote","Strong guideline alignment within authority."
    elif s["fit"]<0.3:
        choice,reason="Decline","Weak alignment. Check the cited evidence."
    else:
        choice,reason="Abstain","Guide fit remains uncertain."
    s.update(advice=choice,reason=reason)
