"""Verify automatic hybrid retrieval and advisory filtering without provider calls."""
import pytest
from server import live_precedents,precedent_review


@pytest.mark.parametrize("embedding_fails",[False,True])
def test_live_hybrid_and_fallback(monkeypatch,embedding_fails):
    """@main Combine both rankings when available. Keep keyword results if embedding fails."""
    keyword=[dict(id="keyword",cid=None)]
    semantic=[dict(id="semantic",cid=None)]
    monkeypatch.setattr(live_precedents,"configured_model",lambda:"test/model")
    monkeypatch.setattr(live_precedents,"has_vectors",lambda *_:True)
    monkeypatch.setattr(live_precedents,"hybrid_disabled",lambda *_:False)
    monkeypatch.setattr(live_precedents,"retrieve",lambda *_:keyword)
    monkeypatch.setattr(live_precedents,"semantic",lambda *_:semantic)

    def embed(*args):
        """@helper Simulate a working or unavailable embedding provider."""
        if embedding_fails:
            raise TimeoutError
        return [1.,0.]

    monkeypatch.setattr(live_precedents,"embed",embed)
    hits,mode=live_precedents.live_matches(None,"new","Property","commercial laundry")
    assert mode==("keyword" if embedding_fails else "hybrid")
    assert {entry["id"] for entry in hits}==({"keyword"} if embedding_fails else {"keyword","semantic"})


@pytest.mark.parametrize("selected,expected,relevant",[
    ([2],"Abstain",["useful"]),([],"Quote",[]),([3],"Quote",None),
])
def test_model_filters_shortlist(monkeypatch,selected,expected,relevant):
    """@main Let the model identify useful precedents and keep the baseline for empty or invalid selections."""
    candidates=[dict(id="distractor",outcome="Decline",operations="unrelated",search_description="Unrelated activity"),
                dict(id="useful",outcome="Quote",operations="linen cleaning",search_description="Commercial linens")]
    monkeypatch.setattr(precedent_review,"live_matches",lambda *_:(candidates,"hybrid"))

    def compare(*args):
        """@helper Check that only de-identified descriptions enter the hybrid comparison."""
        assert args[2]["precedents"][1]["approved_description"]=="Commercial linens"
        return dict(choice="Abstain",reason="Verify the current sprinkler details.",relevant_examples=selected)

    monkeypatch.setattr(precedent_review,"generate",compare)
    state=dict(review_needed=False,fit=.91,total=1_000_000,level=0,exception=False,advice="Quote",
               reason="Initial fit",coverage="Property",operations="linen cleaning",reasons=[])
    precedent_review.compare_precedents(None,dict(id="new",body=state),"actor")
    assert state["advice"]==expected
    assert state.get("precedent_comparison",{}).get("relevant_examples")==relevant
