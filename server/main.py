import asyncio,os
from contextlib import asynccontextmanager
from typing import AsyncIterator
from fastapi import FastAPI,Request
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from .db import LOCAL,connect,initialize,require,reviewer_mode
from .worker import worker
from .embedding_queue import embedding_worker
from .reviewer_session import current_user,get_reviewer_access
from .reviewer_credentials import reviewer_config
from .reviewer_cases import seed_reviewer_cases
from .views import workspace,page
from .download import document

@asynccontextmanager
async def lifespan(app:FastAPI) -> AsyncIterator[None]:
    """@helper Initialize storage and start the durable delivery loop for the app lifespan. Stop on shutdown."""
    if not LOCAL and not os.getenv("BASE_URL","").startswith("https://"):
        raise RuntimeError("Configure HTTPS BASE_URL or start local demo")
    if reviewer_mode():
        reviewer_config()
    initialize()
    seed_reviewer_cases()
    tasks=[asyncio.create_task(worker()),asyncio.create_task(embedding_worker())]
    try:
        yield
    finally:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks,return_exceptions=True)

app=FastAPI(lifespan=lifespan,docs_url=None,redoc_url=None,openapi_url=None)

@app.get("/")
def home(request:Request) -> Response:
    """@main Return login, invited signup or the scoped workspace for a browser request."""
    with connect() as db:
        if reviewer_mode():
            user=current_user(db,request)
            if not user or request.query_params.get("choose_role")=="1":
                return page(request,"login",reviewer_ready=bool(get_reviewer_access(db,request)))
            return workspace(request,db,user)
        if "join" in request.query_params:
            invite=db.execute("select email,name,invite from people where invite=%s and expires>now()",
                              (request.query_params["join"],)).fetchone()
            require(invite,"Unused invitation required",410)
            return page(request,"login",invite=invite)
        u=current_user(db,request)
        return workspace(request,db,u) if u else page(request,"login")

@app.get("/evidence/{did}")
def evidence(request:Request,did:str) -> Response:
    """@main Resolve a session and return protected evidence bytes for a document ID."""
    with connect() as db:
        user=current_user(db,request)
        require(user)
        return document(db,user,did)

from .http import routes
routes(app)
app.mount("/assets",StaticFiles(directory="server/assets",follow_symlink=True),name="assets")

@app.get("/health")
def health() -> dict[str,str]:
    """@main Probe PostgreSQL connectivity for local or hosted checks. Return readiness without secrets."""
    with connect() as db:
        db.execute("select 1 from cases limit 1")
    return {"status":"ready"}
