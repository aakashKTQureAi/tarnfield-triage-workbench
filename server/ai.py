import os
from typing import Any
from openai import OpenAI
from pydantic import BaseModel,Field
from .db import connect,require

class Reading(BaseModel):
    amount:int|None=Field(ge=0,le=10**13)
    source:str
    history:bool
    years:int=Field(ge=0,le=100)
    issued:str
    fire:bool
    unreadable:bool
    exception:bool
    notes:str
    confidence:float=Field(ge=0,le=1)
    fit:float|None=Field(ge=0,le=1)
    flags:list[str]

def reserve(email:str) -> None:
    """@helper Commit a project and account reservation before contacting the model. Fail closed at configured call limits."""
    with connect() as db:
        for key,limit in [('ai',int(os.getenv("AI_MAX_CALLS","20"))),('ai:'+email,int(os.getenv("AI_USER_CALLS","8")))]:
            result=db.execute("""insert into counters values(%s,1) on conflict(id)
               do update set amount=counters.amount+1 returning amount""",(key,)).fetchone()
            require(result and result["amount"]<=limit,"AI allowance reached. Manual review required.",429)

def infer(email:str,items:list[Any],schema:type[BaseModel]) -> Any:
    """@helper Reserve a call then return validated structured output from OpenAI. Fail on refusal, timeout or missing output."""
    reserve(email)
    response=OpenAI(timeout=45,max_retries=0).responses.parse(
        model=os.getenv("OPENAI_MODEL","gpt-5.4-mini"),input=items,text_format=schema,
        max_output_tokens=1800,store=False)
    if response.output_parsed is None:
        raise ValueError("No result")
    return response.output_parsed
