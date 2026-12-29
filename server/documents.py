from psycopg.types.json import Jsonb
from fastapi import HTTPException
from .db import DB,Row,uid,require
from .extract import read_pages
from .facts import facts
from .vision import enrich

def attach(db:DB,user:Row,row:Row,uploads:list[tuple[str,bytes]]) -> None:
    """@helper Validate and append immutable file versions to a locked case. Abort all changes if parsing fails."""
    s=row["body"]
    require(len(s["files"])+len(uploads)<=40,"Limit of 40 documents per case",422)
    for name,data in uploads:
        require(0<len(data)<=5000000,"File must contain 1 byte to 5 MB",413)
        try:
            mime,lines=read_pages(data)
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(422,"Cannot read file. Use PDF, XLSX, PNG or JPEG.") from exc
        extracted=enrich(user["email"],data,mime,lines,facts(lines))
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
