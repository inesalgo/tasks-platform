import os
from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DATABASE_URL = os.getenv("DATABASE_URL")


class TaskCreate(BaseModel):
    title: str


def init_db():
    if not DATABASE_URL:
        return
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id SERIAL PRIMARY KEY,
                    title TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
        conn.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Tasks API", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/tasks")
def list_tasks():
    if not DATABASE_URL:
        raise HTTPException(status_code=503, detail="Database not configured")
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, title, created_at FROM tasks ORDER BY id")
            rows = cur.fetchall()
    return [
        {"id": row[0], "title": row[1], "created_at": row[2].isoformat()}
        for row in rows
    ]


@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate):
    if not DATABASE_URL:
        raise HTTPException(status_code=503, detail="Database not configured")
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO tasks (title) VALUES (%s) RETURNING id, title, created_at",
                (task.title,),
            )
            row = cur.fetchone()
        conn.commit()
    return {"id": row[0], "title": row[1], "created_at": row[2].isoformat()}
