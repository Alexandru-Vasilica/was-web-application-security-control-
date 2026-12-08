import os
import psycopg
from fastapi import FastAPI

DB = os.getenv("DATABASE_URL", "postgresql://app:app@db:5432/app")
app = FastAPI()

@app.get("/summary")
def summary():
    with psycopg.connect(DB, autocommit=True) as c:
        total, done = c.execute("SELECT COUNT(*), COUNT(*) FILTER (WHERE done) FROM todos").fetchone()
        last = c.execute("SELECT title FROM todos ORDER BY id DESC LIMIT 1").fetchone()
    return {"total": total, "done": done, "pending": total - done, "latest": last[0] if last else None}
