"""Postgres access. All application tables live outside the public schema."""
import os
import secrets
from pathlib import Path
from typing import Any
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv
from fastapi import HTTPException

load_dotenv()
Row = dict[str, Any]
DB = psycopg.Connection[Row]
LOCAL = os.getenv("LOCAL_DEMO") == "1"
ROLES = ["Broker","Assistant","Underwriter","Senior","CUO","Auditor","Admin"]
DEMO = ["Alex Brooks","Jamie Lin","A. Reed","S. Chen","J. Park","Taylor Ray","Sam Park","Kim Wells","Jo Diaz"]

def reviewer_mode() -> bool:
    """@helper Return whether this deployment is the isolated reviewer sandbox."""
    return os.getenv("REVIEWER_DEMO")=="1"


def reviewer_identity(role:str) -> str:
    """@helper Return the fixed demo identity for a server-approved role."""
    return f"reviewer-{ROLES.index(role)}@tarnfield.test"


def require(ok: object, message: str="Access denied", status:int=403) -> None:
    """@helper Guard requests. Raise an HTTP error with the supplied detail/status on a false condition."""
    if not ok:
        raise HTTPException(status,message)

def uid() -> str:
    """@helper Return a fresh opaque ID for storage or sessions. No input or writes."""
    return secrets.token_urlsafe(24)

def connect() -> DB:
    """@helper Open a transaction-capable connection from environment or the local launcher. Fail on missing configuration."""
    reviewer=reviewer_mode()
    url=os.getenv("REVIEWER_DATABASE_URL" if reviewer else "DATABASE_URL")
    if reviewer and not url:
        raise RuntimeError("Configure the isolated reviewer database")
    if not url and LOCAL:
        url=Path(".data/dburl").read_text()
    db=psycopg.connect(url or "",row_factory=dict_row,prepare_threshold=None,connect_timeout=8)
    db.execute("set search_path to tarnfield_review" if reviewer else "set search_path to tarnfield")
    return db

def initialize() -> None:
    """@main Initialize isolated tables from packaged SQL and local-only sample accounts. Database errors stop startup."""
    with connect() as db:
        db.execute("create schema if not exists tarnfield_review" if reviewer_mode() else "create schema if not exists tarnfield")
        db.execute(Path(__file__).with_name("schema.sql").read_text())
        if reviewer_mode():
            for role,name in zip(ROLES,DEMO):
                db.execute("insert into people(email,name,role,active) values(%s,%s,%s,true) on conflict do nothing",
                           (reviewer_identity(role),name,role))
        elif LOCAL:
            for i,name in enumerate(DEMO):
                role=(ROLES+["Underwriter","Broker"])[i]
                db.execute("insert into people(email,name,phone,role,active) values(%s,%s,%s,%s,true) on conflict do nothing",
                           (f"user{i}@example.test",name,f"+1202555014{i}",role))
