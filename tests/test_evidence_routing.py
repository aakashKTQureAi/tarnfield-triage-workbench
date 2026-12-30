"""Verify assistant routing at the evidence-confidence boundary."""
from datetime import date
import pytest
from server import assessment


@pytest.mark.parametrize("confidence,flags,assistant",[
    (.8999,[],True),(.90,[],True),(.9001,[],False),(.99,["Unresolved discrepancy"],True),
])
def test_direct_routing(monkeypatch,confidence,flags,assistant):
    """@main Compare the unrounded threshold and protect required review for flagged evidence."""
    def signals(*args):
        """@helper Return the boundary model response."""
        return dict(confidence=confidence,fit=.95,flags=flags,reasons=[])

    monkeypatch.setattr(assessment,"score",signals)
    facts=dict(history=True,years=5,issued=date.today().isoformat(),unreadable=False,fire=False,exception=False)
    s=dict(files=[dict(role="Broker",facts=facts)],stage="Under review",level=0,total=2_000_000,contact_info={"name":"Demo"})
    assessment.assess(s)
    assert s["review_needed"] is assistant
