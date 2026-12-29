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

def require(ok: object, message: str="Access denied", status:int=403) -> None:
    """@helper Guard requests. Raise an HTTP error with the supplied detail/status on a false condition."""
    if not ok:
        raise HTTPException(status,message)

def uid() -> str:
    """@helper Return a fresh opaque ID for storage or sessions. No input or writes."""
    return secrets.token_urlsafe(24)

def connect() -> DB:
    """@helper Open a transaction-capable connection from environment or the local launcher. Fail on missing configuration."""
    url=os.getenv("DATABASE_URL")
    if not url and LOCAL:
        url=Path(".data/dburl").read_text()
    db=psycopg.connect(url or "",row_factory=dict_row,prepare_threshold=None,connect_timeout=8)
    db.execute("set search_path to tarnfield")
    return db

def initialize() -> None:
    """@main Initialize isolated tables from packaged SQL and local-only sample accounts. Database errors stop startup."""
    with connect() as db:
        db.execute("create schema if not exists tarnfield")
        db.execute(Path(__file__).with_name("schema.sql").read_text())
        if LOCAL:
            for i,name in enumerate(DEMO):
                role=(ROLES+["Underwriter","Broker"])[i]
                db.execute("insert into people(email,name,phone,role,active) values(%s,%s,%s,%s,true) on conflict do nothing",
                           (f"user{i}@example.test",name,f"+1202555014{i}",role))
