"""Use ranked precedents to reconsider advisory output without changing underwriting rules."""
from typing import Literal
from pydantic import BaseModel,Field
from .advice import next_tier
from .analysis import generate
from .db import DB,Row
from .precedents import keywords
from .live_precedents import live_matches
from .underwriting_guide import guide_context
from .ai_prompt import configured_prompt


class Comparison(BaseModel):
    """Return an internal recommendation and a concise reason based on the current evidence."""
    choice:Literal["Quote","Decline","Refer","Abstain"]
    reason:str=Field(min_length=1,max_length=1000)


class HybridComparison(Comparison):
    """Identify which numbered precedents are materially relevant to the current risk."""
    relevant_examples:list[int]=Field(max_length=5)


def compare_precedents(db:DB,row:Row,actor:str) -> None:
    """@main Reassess eligible model advice using up to five approved examples. Preserve first-pass advice and scores."""
    s=row["body"]
    s.pop("precedent_comparison",None)
    if s["review_needed"] or s.get("fit") is None or next_tier(s)>s["level"]:
        return
    coverage,operations=s.get("coverage",""),s.get("operations","")
    matches,search_mode=live_matches(db,row["id"],coverage,operations)
    if not matches:
        return
    current=set(keywords(operations))
    precedents=[{"number":i,"outcome":item["outcome"],
                 "shared_keywords":[word for word in keywords(item["operations"]) if word in current]}
                for i,item in enumerate(matches,1)]
    if search_mode=="hybrid":
        for precedent,match in zip(precedents,matches):
            if match["search_description"]:
                precedent["approved_description"]=match["search_description"]
    baseline={"choice":s["advice"],"reason":s["reason"]}
    hybrid=search_mode=="hybrid"
    instruction=("First select the numbered cases whose operations and material risk facts are comparable. "
                 "Discard distracting or weak matches. Return an empty selection when none are useful. "
                 "Then reconsider the advisory using only those cases. ") if hybrid else ""
    result=generate(actor,configured_prompt(instruction+"Reconsider the advisory choice using the current evidence and guide assessment. "
        "Past decisions are context only. Explain what the matches add or where they differ. "
        "Change advice only for a reason supported by current evidence. Do not invent terms or pricing. "
        "Keep the original choice when matches add nothing. If evidence is insufficient, abstain."
        +guide_context(s.get("underwriting_guide",{})),"comparison",s.get("ai_configuration_version",0)),
        {"coverage":coverage,"operations":operations,"case_reasons":s["reasons"],"assistant_finding":s.get("finding"),
         "baseline":baseline,"precedents":precedents},HybridComparison if hybrid else Comparison)
    if not result or not result.get("reason","").strip() or s["level"]==2 and result["choice"]=="Refer":
        return
    shortlisted=[item["id"] for item in matches]
    relevant=[]
    if hybrid:
        numbers=result.get("relevant_examples")
        if not isinstance(numbers,list) or any(type(n) is not int or not 1<=n<=len(matches) for n in numbers):
            return
        relevant=[shortlisted[n-1] for n in dict.fromkeys(numbers)]
    applied=result if relevant or not hybrid else baseline
    s["precedent_comparison"]={"baseline":baseline,"revised":applied,"search_mode":search_mode,
                               "examples":shortlisted,"relevant_examples":relevant,"ai_configuration_version":s.get("ai_configuration_version",0)}
    if applied is result:
        s.update(advice=result["choice"],reason=result["reason"].strip(),summary="")
