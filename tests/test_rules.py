from datetime import date,timedelta
import pytest
from hypothesis import given,strategies as st
from fastapi import HTTPException
from server.facts import facts,recent
from server.advice import next_tier,advise
from server.intake import dollars,validate
from server.assessment import assess

@given(st.integers(0,10**11))
def test_limits(total):
    """@main Verify the required tier for generated insured sums. Assert exact bounds."""
    assert next_tier(dict(total=total,exception=False))==int(total>10**7)+int(total>5*10**7)

@pytest.mark.parametrize('total,tier',[(10**7,0),(10000001,1),(50000000,1),(50000001,2)])
def test_boundaries(total,tier):
    """@main Assert a fixed insured amount routes to the supplied tier. No writes."""
    assert next_tier(dict(total=total,exception=False))==tier

@pytest.mark.parametrize('fit,choice',[(0,'Decline'),(.3,'Abstain'),(.8,'Abstain'),(.81,'Quote'),(None,'Abstain')])
def test_fit(fit,choice):
    """@main Compare numeric and missing fit against the expected advisory outcome. No writes."""
    s=dict(total=3,level=0,exception=False,review_needed=False,fit=fit)
    advise(s)
    assert s["advice"]==choice
    s["exception"]=True
    advise(s)
    assert s["advice"]=="Refer"

def test_documents():
    """@main Assert dated evidence boundaries and conflicting values. No arguments, returns or persistent changes."""
    for age,valid in [(-1,False),(0,True),(90,True),(91,False)]:
        assert recent(facts([f"Claims history 5 years issued {date.today()-timedelta(days=age)}"]))==valid
    assert not recent(facts([]))
    assert dollars("-4")==0
    s=dict(agency="X",address="A",locations="A",operations="Office",whatsapp="yes",coverage="Property",building="3000000")
    s["files"]=[dict(role="Broker",name="p",facts=facts(["Page 1: Building value: $2M","Page 2: Building value: $3M"]))]
    with pytest.raises(HTTPException):
        validate(s,{})
    validate(s,dict(confirmed="3000000"))
    s.update(stage="Draft",level=0)
    assess(s)
    assert s["flagged"] and s["confirmed"]==3000000 and s["fit"] is None

def test_multiple_buildings():
    """@main Verify additional contents affect authority. Reject malformed values. No input or persistence."""
    from server.intake import schedule
    with pytest.raises(HTTPException):
        schedule("invalid")
    s=dict(agency="X",address="A",locations="A",operations="Shop",whatsapp="yes",coverage="Property",
           building="1000000",files=[],exception=False,additional_buildings=schedule("Main St | Shop | 9000000 | 1"))
    validate(s,{})
    assert s["total"]==10000001 and next_tier(s)==1

def test_building_rows():
    """@main Verify typed building fields preserve literal separators and ignore empty rows."""
    from server.intake import building_rows
    assert building_rows([["","", "", ""],["12 | Oak","Office","2,000",""]])==[
        {"address":"12 | Oak","use":"Office","building":2000,"contents":0}]
    with pytest.raises(HTTPException):
        building_rows([["12 Oak","","20",""]])
