#!/usr/bin/env python3
"""
Paper 4 AWS testbed - aplikasi target FastAPI.
Menyediakan trafik aplikasi yang realistis dan BERLABEL untuk ground truth:
login/logout, upload/download, dashboard, data sintetis di SQLite.

Setiap permintaan dicatat ke application log dengan label ground truth:
  - benign : permintaan sah (kredensial benar, ukuran wajar, laju wajar)
  - attack : pola serangan (brute force login gagal beruntun, flooding, payload
             abnormal) ditandai dari perilaku, bukan dari hasil deteksi model.

Log ini (JSON per baris) dipakai notebook SageMaker untuk melabeli aliran, sehingga
hasil pengujian dapat dilaporkan sebagai hasil serangan nyata, bukan tebakan jadwal.

Jalankan: uvicorn server:app --host 0.0.0.0 --port 8000
"""
import json
import os
import sqlite3
import time
from datetime import datetime, timezone

from fastapi import FastAPI, Request, Form, UploadFile, File, Response
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse

APP_LOG = "/opt/app/logs/application.jsonl"
DB = "/opt/app/data/app.db"
os.makedirs(os.path.dirname(APP_LOG), exist_ok=True)
os.makedirs(os.path.dirname(DB), exist_ok=True)

# Kredensial sah untuk trafik normal. Brute force attacker TIDAK memakai ini.
VALID_USERS = {"alice": "wonderland-9271", "bob": "builder-5513", "demo": "demo-portal-4408"}

# Ambang perilaku untuk menandai serangan pada level aplikasi (ground truth kasar
# per permintaan; label aliran final disusun di SageMaker dari korelasi waktu).
FAIL_WINDOW_S = 10.0
FAIL_THRESHOLD = 8          # >= 8 login gagal dalam 10 detik dari satu IP -> brute force
BIG_UPLOAD_BYTES = 5_000_000  # unggahan sangat besar -> anomali volume

app = FastAPI()
_fail_hits = {}             # ip -> list[timestamp] login gagal


def db():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS files (id INTEGER PRIMARY KEY, name TEXT, size INT, ts TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, kind TEXT, ok INT, ts TEXT)")
    return con


def client_ip(request: Request) -> str:
    fwd = request.headers.get("x-forwarded-for")
    return fwd.split(",")[0].strip() if fwd else (request.client.host if request.client else "unknown")


def log_request(request: Request, endpoint: str, label: str, detail: dict):
    rec = dict(
        ts=datetime.now(timezone.utc).isoformat(),
        monotonic=time.monotonic(),
        ip=client_ip(request),
        method=request.method,
        endpoint=endpoint,
        label=label,                 # benign | attack
        ua=request.headers.get("user-agent", ""),
        **detail,
    )
    with open(APP_LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")


def note_failed_login(ip: str) -> bool:
    now = time.monotonic()
    hits = [t for t in _fail_hits.get(ip, []) if now - t <= FAIL_WINDOW_S]
    hits.append(now)
    _fail_hits[ip] = hits
    return len(hits) >= FAIL_THRESHOLD


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    log_request(request, "/", "benign", {"status": 200})
    return "<html><body><h3>paper4 target</h3><p>FastAPI aktif.</p></body></html>"


@app.get("/health", response_class=PlainTextResponse)
def health(request: Request):
    log_request(request, "/health", "benign", {"status": 200})
    return "ok"


@app.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    ok = VALID_USERS.get(username) == password
    con = db()
    con.execute("INSERT INTO events(kind,ok,ts) VALUES(?,?,?)",
                ("login", int(ok), datetime.now(timezone.utc).isoformat()))
    con.commit(); con.close()
    if ok:
        log_request(request, "/login", "benign", {"status": 200, "user": username, "ok": True})
        return JSONResponse({"ok": True, "token": f"session-{username}-{int(time.time())}"})
    brute = note_failed_login(client_ip(request))
    log_request(request, "/login", "attack" if brute else "benign",
                {"status": 401, "user": username, "ok": False, "brute": brute})
    return JSONResponse({"ok": False}, status_code=401)


@app.post("/logout")
def logout(request: Request):
    log_request(request, "/logout", "benign", {"status": 200})
    return {"ok": True}


@app.post("/upload")
async def upload(request: Request, f: UploadFile = File(...)):
    data = await f.read()
    size = len(data)
    con = db()
    con.execute("INSERT INTO files(name,size,ts) VALUES(?,?,?)",
                (f.filename, size, datetime.now(timezone.utc).isoformat()))
    con.commit(); con.close()
    label = "attack" if size >= BIG_UPLOAD_BYTES else "benign"
    log_request(request, "/upload", label, {"status": 200, "bytes": size})
    return {"ok": True, "bytes": size}


@app.get("/download")
def download(request: Request, size: int = 1024):
    size = max(0, min(size, 10_000_000))
    label = "attack" if size >= BIG_UPLOAD_BYTES else "benign"
    log_request(request, "/download", label, {"status": 200, "bytes": size})
    return Response(content=b"x" * size, media_type="application/octet-stream")


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    con = db()
    nf = con.execute("SELECT COUNT(*) FROM files").fetchone()[0]
    ne = con.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    con.close()
    log_request(request, "/dashboard", "benign", {"status": 200})
    return f"<html><body><h3>Dashboard</h3><p>files={nf} events={ne}</p></body></html>"
