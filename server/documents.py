from psycopg.types.json import Jsonb
from fastapi import HTTPException
from .db import DB,Row,uid,require
from .extract import read_pages
from .facts import facts
from .vision import enrich
from .underwriting_guide import snapshot_guide
from .ai_prompt import snapshot_configuration

def attach(db:DB,user:Row,row:Row,uploads:list[tuple[str,bytes]],*,allow_ai:bool=True,refresh_guide:bool=False) -> None:
    """@helper Validate and append immutable file versions, optionally enhancing parsed facts with AI."""
    s=row["body"]
    require(len(s["files"])+len(uploads)<=40,"Limit of 40 documents per case",422)
    if allow_ai and (uploads or refresh_guide):
        snapshot_guide(db,s)
        snapshot_configuration(db,s)
    for name,data in uploads:
        require(0<len(data)<=5000000,"File must contain 1 byte to 5 MB",413)
        try:
            mime,lines=read_pages(data)
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(422,"Cannot read file. Use PDF, XLSX, PNG or JPEG.") from exc
        extracted=facts(lines)
        if allow_ai:
            guide=s.get("underwriting_guide",{})
            version=s.get("ai_configuration_version",0)
            extracted=enrich(user["email"],data,mime,lines,extracted,guide,configuration_version=version)
            if extracted.get("ai"):
                extracted["ai_configuration_version"]=version
            if extracted.get("ai") and guide:
                extracted["underwriting_guide_version"]=guide["id"]
        did=uid()
        db.execute("""insert into documents(id,cid,actor,filename,mime,content,facts)
                 values(%s,%s,%s,%s,%s,%s,%s)""",(did,row['id'],user['email'],name,mime,data,Jsonb(extracted)))
        for old in s["files"]:
            if old["name"]==name and old["actor"]==user["email"]:
                old["old"]=True
        s["files"].append({"id":did,"name":name,"actor":user["email"],"role":user["role"],
                           "version":len(s["files"])+1,"facts":extracted})
        if s["stage"]=="Draft":
            s.pop("confirmed",None)
