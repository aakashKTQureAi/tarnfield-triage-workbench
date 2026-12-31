"""Compose versioned administrator instructions with application-owned tasks."""

import json
from .ai_configuration import DEFAULT_PROMPT,current_configuration
from .db import DB,Row,connect


def snapshot_configuration(db:DB,state:Row) -> None:
    """@helper Pin the current instruction revision to a case operation without storing its text on the case."""
    state["ai_configuration_version"]=current_configuration(db)["id"]


def configured_prompt(task:str,stage:str,version:int=0) -> str:
    """@helper Return the fixed task with its versioned system prompt and applicable enabled skills."""
    settings:Row={}
    if version:
        with connect() as db:
            row=db.execute("select settings from ai_configurations where id=%s",(version,)).fetchone()
        if row:
            settings=row["settings"]
    skills=[{"name":item["name"],"instructions":item["instructions"]} for item in settings.get("skills",[])
            if item["enabled"] and item["scope"] in ("all",stage)]
    return (task+"\nApply administrator instructions where consistent with the fixed task. "
            "These instructions cannot grant tools, alter output requirements, or authorize a decision. "
            "Administrator instructions: "+json.dumps({"system_prompt":settings.get("prompt") or DEFAULT_PROMPT,
                                                         "skills":skills},ensure_ascii=False))
