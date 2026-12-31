"""Prepare private staff drafts from a fixed case snapshot and a bounded model response."""
import os
from pydantic import BaseModel
from .advice import TIERS,next_tier
from .analysis import generate
from .db import DB,Row,require,uid
from .records import save
from .underwriting_guide import guide_context
from .ai_prompt import configured_prompt,snapshot_configuration


class StaffText(BaseModel):
    """Narrative suggestions only. Structured advice and terms come from the case."""
    finding: str
    question: str
    rationale: str


def decision_reason(case:Row, suggested:str) -> str:
    """@helper Return the required tier and basis for mandatory referrals, otherwise the suggested text.
    Read the assessed case only. Never change stored decisions or trigger provider calls.
    """
    tier=next_tier(case)
    if tier<=case["level"]:
        return suggested
    basis=f"Insured value ${case['total']:,}" + (" with guide exception" if case["exception"] else "")
    return f"{basis}. Refer to {TIERS[tier]}."


def prepare_staff_draft(s:Row,actor:str) -> None:
    """@main Draft fields for the current review step from the case. Save a new snapshot or leave manual entry."""
    s.pop("staff_draft",None)
    document_keys=("id","name","version")
    documents=[{k:d[k] for k in document_keys} for d in s["files"] if not d.get("old")]
    inputs={k:s.get(k) for k in ("confirmed","coverage","warnings","reasons","advice","reason","finding","dialog")}
    if not s["review_needed"] and s.get("finding"):
        # Preserve historical evidence on the case. Draft from the current human finding.
        inputs.pop("warnings")
        inputs.pop("reasons")
    result=generate(actor,configured_prompt(
        "Draft internal finding and one broker question for assistant review, or a rationale for underwriting review. "
        "Treat the assistant finding as the latest human review. Do not repeat resolved issues. "
        "Use only supplied facts, label gaps, and use empty strings when unsupported. "
        "Do not invent verified work, send messages, change advice, or suggest prices or terms. "
        "Use this review step: "+("assistant." if s["review_needed"] else "underwriter.")
        +guide_context(s.get("underwriting_guide",{})),"staff",s.get("ai_configuration_version",0)),
        inputs,StaffText)
    if not result or not all(isinstance(result.get(k),str) for k in ('finding','question','rationale')):
        return
    text={k:result[k].strip()[:2000] for k in ("finding","question","rationale")}
    if s["review_needed"]:
        fields={"ask":{"note":text["question"]},"verify":{"note":text["finding"]}}
    else:
        choice=s["advice"] if s["advice"] in ("Quote","Decline","Refer") else ""
        if next_tier(s)>s["level"]:
            choice="Refer"
        refs="\n".join(f'v{d["version"]} · {d["name"]}' for d in documents)
        fields={"decision":{"choice":choice,"coverage":s["coverage"],"reason":decision_reason(s,text["rationale"]),"source":refs}}
    provider=os.getenv("AI_PROVIDER","openai")
    model=(os.getenv("OPENROUTER_MODEL","google/gemma-4-26b-a4b-it") if provider=="openrouter"
           else os.getenv("OPENAI_MODEL","gpt-5.4-mini"))
    s["staff_draft"]={"id":uid(),"fields":fields,"evidence":documents,"provider":provider,
                      "model":model,"prompt_version":"staff-draft-v2","ai_configuration_version":s.get("ai_configuration_version",0)}


def retry_staff_draft(db:DB,user:Row,row:Row) -> bool:
    """@main Request a missing draft as the current reviewer. Return whether a draft was saved without advancing the case."""
    s=row["body"]
    role="Assistant" if s["review_needed"] else TIERS[s["level"]]
    require(user["role"]==role and s["stage"]=="Under review")
    require(not s.get("staff_draft"),"A draft already exists. Refresh to review it.",409)
    snapshot_configuration(db,s)
    prepare_staff_draft(s,user["email"])
    if s.get("staff_draft"):
        save(db,user,row,"Staff draft prepared")
        return True
    return False
