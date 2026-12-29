import json
import os
from typing import Any
from fastapi import FastAPI,Request,HTTPException
from fastapi.responses import Response
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile
from .db import LOCAL,require
from .views import page
from .post import post

def routes(app:FastAPI) -> None:
    """@helper Install request guards and form handlers on the provided application. No return."""
    @app.middleware("http")
    async def secure(req:Request,call_next:Any) -> Response:
        """@helper Enforce host, origin and body limits before dispatch. Return an uncached browser response."""
        origin=os.getenv("BASE_URL","") if not LOCAL else "http://"+req.headers.get("host","")
        if LOCAL and req.url.hostname not in ("localhost","127.0.0.1","testserver"):
            return Response(status_code=403)
        if req.method=="POST":
            if req.headers.get("origin")!=origin:
                return Response("Invalid origin",403)
            size=req.headers.get("content-length","")
            if not size.isdigit() or int(size)>16000000:
                return Response("Maximum request size is 16 MB",413)
        response=await call_next(req)
        response.headers.update({"Cache-Control":"no-store","X-Content-Type-Options":"nosniff",
            "Referrer-Policy":"same-origin","Content-Security-Policy":"default-src 'self'; img-src 'self' data:; frame-ancestors 'none'; form-action 'self'"})
        return response

    @app.exception_handler(HTTPException)
    async def problem(req:Request,exc:HTTPException) -> Response:
        """@helper Render an HTTP validation error for a request. Preserve the status code."""
        response=page(req,"error",message=exc.detail)
        response.status_code=exc.status_code
        return response

    @app.post("/")
    async def submit(request:Request) -> Response:
        """@main Bound the uploaded files and run blocking database work off the ASGI loop. Return page or redirect."""
        async with request.form(max_files=8,max_fields=500,max_part_size=32000) as body:
            fields={k:v.strip() for k,v in body.items() if isinstance(v,str)}
            require(fields.get("op"),"Choose an action",422)
            if fields["op"]=="login":
                require(fields.get("email") and fields.get("phone"),"Enter both contact details",422)
            if fields["op"]=="verify_login":
                require(fields.get("challenge"),"Request a new verification code",422)
            fields.pop("building_rows",None)
            if "building_editor" in fields:
                columns=[body.getlist("extra_"+key) for key in ("address","use","value","contents")]
                require(len({len(col) for col in columns})==1,"Building details are incomplete",422)
                fields["building_rows"]=json.dumps(list(zip(*columns)))
            files=[(u.filename[:160],await u.read()) for u in body.getlist("files") if isinstance(u,UploadFile) and u.filename]
            require(all(0<len(data)<=5000000 for _,data in files),"Files must contain 1 byte to 5 MB",413)
            return await run_in_threadpool(post,request,fields,files,[str(x) for x in body.getlist("selected")])
