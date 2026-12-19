import hashlib
import os
import secrets
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from app.submit import load_deadline, deadline_status, MAX_SIZE, ALLOWED_TYPES

app = FastAPI(title="Deadline Rescue")
auth = HTTPBasic()
root = Path(os.getenv("DR_DATA", "/data"))


@contextmanager
def database():
    url = os.getenv("DATABASE_URL")
    if url:
        import psycopg
        conn = psycopg.connect(url)
    else:
        conn = sqlite3.connect(root / "portal.db")
    try:
        def query(sql, args=()):
            return conn.execute(sql.replace("?", "%s") if url else sql, args)
        query("CREATE TABLE IF NOT EXISTS receipts (id TEXT PRIMARY KEY, owner TEXT, filename TEXT, stamp TEXT, state TEXT, digest TEXT)")
        query("CREATE TABLE IF NOT EXISTS events (stamp TEXT, actor TEXT, action TEXT, item TEXT)")
        yield query
        conn.commit()
    finally:
        conn.close()


def user(creds: HTTPBasicCredentials = Depends(auth)):
    for role in ("student", "reviewer", "demo", "admin"):
        password = os.getenv("DR_" + role.upper())
        if password and creds.username == role and secrets.compare_digest(password.encode(), creds.password.encode()):
            return role
    raise HTTPException(401, "Invalid login", headers={"WWW-Authenticate": "Basic"})


def now():
    return datetime.now(timezone.utc)


def log(q, actor, action, item):
    q("INSERT INTO events VALUES (?,?,?,?)", (now().isoformat(), actor, action, item))


def write_guard(request: Request):
    if request.headers.get("X-Rescue") != "1":
        raise HTTPException(403)


@app.get("/")
def home(actor=Depends(user)):
    return FileResponse(Path(__file__).with_name("index.html"))


@app.get("/records")
def records(actor=Depends(user)):
    with database() as q:
        rows = q("SELECT * FROM receipts WHERE owner=? OR ?='admin' ORDER BY stamp DESC", (actor, actor)).fetchall()
        events = q("SELECT * FROM events WHERE actor=? OR ?='admin' ORDER BY stamp DESC LIMIT 20", (actor, actor)).fetchall()
    return dict(actor=actor, rows=rows, events=events)


@app.post("/upload", status_code=201, dependencies=[Depends(write_guard)])
def upload(file: UploadFile, actor=Depends(user)):
    name = file.filename or ""
    if Path(name).name != name or "\\" in name or not name.isprintable() or Path(name).suffix.lower() not in ALLOWED_TYPES:
        raise HTTPException(400, "Choose a PDF, Word or text file")
    data = file.file.read(MAX_SIZE + 1)
    if not 0 < len(data) <= MAX_SIZE:
        raise HTTPException(400, "Choose a nonempty file up to 25 MiB")
    stamp = now()
    status = deadline_status(stamp, load_deadline())
    key = uuid.uuid4().hex
    digest = hashlib.sha256(data).hexdigest()
    for copy in ("original", "backup"):
        path = root / copy / key
        path.parent.mkdir(exist_ok=True)
        with path.open("xb") as out:
            out.write(data)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise HTTPException(500, "Copy verification failed")
    with database() as q:
        q("INSERT INTO receipts VALUES (?,?,?,?,?,?)", (key, actor, name, stamp.isoformat(), status, digest))
        log(q, actor, "Upload verified", key)
    return dict(id=key, deadline_status=status)


@app.post("/recover/{key}", dependencies=[Depends(write_guard)])
def recover(key: str, actor=Depends(user)):
    with database() as q:
        row = q("SELECT digest FROM receipts WHERE id=? AND (owner=? OR ?='admin')", (key, actor, actor)).fetchone()
        if not row:
            raise HTTPException(404)
        path = root / "backup" / key
        data = path.read_bytes() if path.is_file() else b""
        valid = hashlib.sha256(data).hexdigest() == row[0]
        log(q, actor, "Recovery verified" if valid else "Recovery blocked", key)
    if not valid:
        raise HTTPException(409, "Backup missing or modified")
    return Response(data, media_type="application/octet-stream", headers={"Cache-Control": "no-store"})
