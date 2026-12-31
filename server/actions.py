from .db import DB,Row,require
from .staff import staff_change
from .cases import draft
from .records import get_case
from .clarify import clarify
from .decision import decide
from .examples import add_label,moderate
from .training import run
from .jobs import release
from .retrieval_eval import evaluate_retrieval,grade_retrieval
from .live_retrieval_settings import change_live_retrieval
from .underwriting_guide import publish_guide
from .ai_configuration import publish_configuration

def action(db:DB,user:Row,f:Row,files:list[tuple[str,bytes]],selected:list[str]) -> str:
    """@main Dispatch a validated session form inside its transaction. Return the destination after enforcing access."""
    op=f["op"]
    if op=="sample":
        from .samples import sample
        return "/?case="+sample(db,user,f["sample"])
    if op in ("invite","staff"):
        staff_change(db,user,f)
        return "/"
    if op in ("publish_ai_prompt","publish_ai_skill"):
        return publish_configuration(db,user,f)
    if op=="publish_underwriting_guide":
        return publish_guide(db,user,f)
    if op=="change_live_retrieval":
        return change_live_retrieval(db,user,f)
    if op=="compare_retrieval":
        return evaluate_retrieval(db,user,f)
    if op=="grade_retrieval":
        return grade_retrieval(db,user,f)
    if op in ("moderate","train","evaluate","import"):
        if op=="moderate":
            moderate(db,user,f)
        elif op=="import":
            from .history import historical
            historical(db,user,f,files)
        else:
            run(db,user,f,selected)
            return "/?dataset=1&view=runs"
        return "/?dataset=1"
    cid=f.get("cid","")
    if not cid:
        require(op=="draft","Start with a draft",422)
        return "/?case="+draft(db,user,f,files)+"&created=1"
    else:
        row=get_case(db,user,cid,True)
        require(str(row["version"])==f.get("version"),"This submission changed. Reload before saving.",409)
        if op in ("draft","submit"):
            draft(db,user,f,files,row)
        elif op=="label":
            add_label(db,user,row,f["tag"])
        elif op=="prepare_draft":
            from .staff_drafts import retry_staff_draft
            if not retry_staff_draft(db,user,row):
                return '/?case='+cid+'&draft_unavailable=1'
        elif op=="decision":
            decide(db,user,row,f,files)
        elif op=="send":
            release(db,user,row)
        else:
            clarify(db,user,row,f,files)
    return "/?case="+cid
