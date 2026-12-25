import json, logging, os, time, uuid
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request, Response
from pydantic import BaseModel
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

STUDENT_ID = os.getenv("STUDENT_ID", "20222022655")
logger = logging.getLogger("notes-api")
logger.setLevel(logging.INFO)
h = logging.StreamHandler()
h.setFormatter(logging.Formatter('{"ts":"%(asctime)s","level":"%(levelname)s","student_id":"' + STUDENT_ID + '","msg":"%(message)s"}'))
logger.handlers = [h]

REQ_COUNT = Counter("http_requests_total", "Total HTTP requests", ["method", "endpoint", "http_status"])
REQ_LATENCY = Histogram("http_request_duration_seconds", "Request latency", ["method", "endpoint"])
notes = {1: {"id": 1, "title": "ESOF401", "content": STUDENT_ID}}
next_id = 2

class NoteIn(BaseModel):
    title: str
    content: str

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("App started")
    yield

app = FastAPI(title=f"Notes API - {STUDENT_ID}", lifespan=lifespan)

@app.middleware("http")
async def mw(request: Request, call_next):
    t0 = time.time()
    res = await call_next(request)
    path = request.url.path
    if path != "/metrics":
        REQ_COUNT.labels(request.method, path, str(res.status_code)).inc()
        REQ_LATENCY.labels(request.method, path).observe(time.time() - t0)
        (logger.warning if res.status_code >= 400 else logger.info)(f"{request.method} {path} -> {res.status_code} id={str(uuid.uuid4())[:8]}")
    return res

@app.get("/health")
def health(): return {"status": "healthy", "student_id": STUDENT_ID}

@app.get("/metrics")
def metrics(): return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.get("/notes")
def list_notes(): return list(notes.values())

@app.post("/notes", status_code=201)
def create_note(note: NoteIn):
    global next_id
    notes[next_id] = {"id": next_id, **note.model_dump()}
    next_id += 1
    return notes[next_id - 1]

@app.delete("/notes/{note_id}")
def delete_note(note_id: int):
    if note_id not in notes:
        raise HTTPException(404, "Not found")
    return {"deleted": notes.pop(note_id)}

@app.get("/slow")
def slow():
    time.sleep(0.6)
    return {"slow": True}
