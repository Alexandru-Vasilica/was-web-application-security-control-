import json, os, socket, time, urllib.request
from contextlib import asynccontextmanager
import psycopg, redis
from fastapi import FastAPI
from pydantic import BaseModel

DB = os.getenv("DATABASE_URL", "postgresql://app:app@db:5432/app")
cache = redis.Redis(host=os.getenv("REDIS_HOST", "cache"), decode_responses=True)

def conn():
    return psycopg.connect(DB, autocommit=True)

@asynccontextmanager
async def lifespan(app):
    for _ in range(30):  # wait for the database container
        try:
            with conn() as c:
                c.execute("CREATE TABLE IF NOT EXISTS todos (id SERIAL PRIMARY KEY, title TEXT NOT NULL, done BOOLEAN DEFAULT FALSE)")
            break
        except psycopg.OperationalError:
            time.sleep(1)
    yield

app = FastAPI(lifespan=lifespan)

class Todo(BaseModel):
    title: str

def bust():
    try:
        cache.delete("todos")
    except redis.RedisError:
        pass

def ms(t0):
    return round((time.perf_counter() - t0) * 1000, 1)

@app.get("/todos")
def todos():
    t0 = time.perf_counter()
    try:
        hit = cache.get("todos")
    except redis.RedisError:
        hit = None
    if hit:
        return {"items": json.loads(hit), "source": "cache", "host": socket.gethostname(), "ms": ms(t0)}
    with conn() as c:
        rows = c.execute("SELECT id, title, done FROM todos ORDER BY id").fetchall()
    items = [{"id": i, "title": t, "done": d} for i, t, d in rows]
    try:
        cache.set("todos", json.dumps(items), ex=10)
    except redis.RedisError:
        pass
    return {"items": items, "source": "database", "host": socket.gethostname(), "ms": ms(t0)}

@app.post("/todos")
def add(t: Todo):
    with conn() as c:
        c.execute("INSERT INTO todos (title) VALUES (%s)", (t.title,))
    bust()
    return {"ok": True}

@app.post("/todos/{tid}/toggle")
def toggle(tid: int):
    with conn() as c:
        c.execute("UPDATE todos SET done = NOT done WHERE id = %s", (tid,))
    bust()
    return {"ok": True}

@app.delete("/todos/{tid}")
def delete(tid: int):
    with conn() as c:
        c.execute("DELETE FROM todos WHERE id = %s", (tid,))
    bust()
    return {"ok": True}

@app.get("/stats")
def stats():
    """Shows data from the optional 'stats' service if it exists on the network."""
    try:
        with urllib.request.urlopen("http://stats:8001/summary", timeout=1) as r:
            return {"available": True, **json.load(r)}
    except Exception:
        return {"available": False}

@app.get("/health")
def health():
    def ok(fn):
        try:
            fn()
            return True
        except Exception:
            return False
    def db_ping():
        with conn() as c:
            c.execute("SELECT 1")
    return {"host": socket.gethostname(), "db": ok(db_ping), "cache": ok(cache.ping), "stats": stats()}
