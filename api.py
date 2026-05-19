from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime
import psycopg
import json
import os

app = FastAPI()

# ---------------------------------------------------------------------------
# DB connection helper
# ---------------------------------------------------------------------------

def get_conn():
    conninfo = (
        f"host={os.getenv('DB_HOST', 'localhost')} "
        f"port={os.getenv('DB_PORT', '5432')} "
        f"dbname={os.getenv('DB_NAME', 'postgres')} "
        f"user={os.getenv('DB_USER', 'postgres')} "
        f"password={os.getenv('DB_PASSWORD', 'postgres')}"
    )
    return psycopg.connect(conninfo)

# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class UserCreate(BaseModel):
    first_name: Optional[str] = None
    last_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None

class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip: Optional[str] = None

class EventCreate(BaseModel):
    event_type: Optional[str] = None
    userid: Optional[int] = None
    payload: Any
    status: Optional[str] = "pending"

class EventUpdate(BaseModel):
    event_type: Optional[str] = None
    userid: Optional[int] = None
    payload: Optional[Any] = None
    status: Optional[str] = None
    processed_at: Optional[datetime] = None

# ---------------------------------------------------------------------------
# Users CRUD
# ---------------------------------------------------------------------------

@app.get("/health", status_code=200)
def say_hello():
    return {"message": "Hello, World!"}

@app.get("/users")
def list_users(page: int = 1, limit: int = 20):
    offset = (page - 1) * limit
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM users ORDER BY id LIMIT %s OFFSET %s", (limit, offset))
            cols = [desc[0] for desc in cur.description]
            return [dict(zip(cols, row)) for row in cur.fetchall()]

@app.get("/users/{user_id}")
def get_user(user_id: int):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM users WHERE id = %s", (user_id,))
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="User not found")
            cols = [desc[0] for desc in cur.description]
            return dict(zip(cols, row))

@app.post("/users", status_code=201)
def create_user(user: UserCreate):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO users
                   (first_name, last_name, email, phone, address, city, state, zip)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                   RETURNING *""",
                (user.first_name, user.last_name, user.email, user.phone,
                 user.address, user.city, user.state, user.zip),
            )
            row = cur.fetchone()
            cols = [desc[0] for desc in cur.description]
            return dict(zip(cols, row))

@app.put("/users/{user_id}")
def update_user(user_id: int, user: UserUpdate):
    fields = {k: v for k, v in user.model_dump().items() if v is not None}
    if not fields:
        raise HTTPException(status_code=400, detail="No fields to update")
    fields["updated_at"] = datetime.now()
    set_clause = ", ".join(f"{k} = %s" for k in fields)
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"UPDATE users SET {set_clause} WHERE id = %s RETURNING *",
                (*fields.values(), user_id),
            )
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="User not found")
            cols = [desc[0] for desc in cur.description]
            return dict(zip(cols, row))

@app.delete("/users/{user_id}", status_code=204)
def delete_user(user_id: int):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM users WHERE id = %s RETURNING id", (user_id,))
            if not cur.fetchone():
                raise HTTPException(status_code=404, detail="User not found")

# ---------------------------------------------------------------------------
# Events CRUD
# ---------------------------------------------------------------------------

@app.get("/events")
def list_events(page: int = 1, limit: int = 20):
    offset = (page - 1) * limit
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM events ORDER BY id LIMIT %s OFFSET %s", (limit, offset))
            cols = [desc[0] for desc in cur.description]
            return [dict(zip(cols, row)) for row in cur.fetchall()]

@app.get("/events/{event_id}")
def get_event(event_id: int):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM events WHERE id = %s", (event_id,))
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Event not found")
            cols = [desc[0] for desc in cur.description]
            return dict(zip(cols, row))

@app.post("/events", status_code=201)
def create_event(event: EventCreate):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO events (event_type, userid, payload, status)
                   VALUES (%s, %s, %s, %s)
                   RETURNING *""",
                (event.event_type, event.userid,
                 json.dumps(event.payload), event.status),
            )
            row = cur.fetchone()
            cols = [desc[0] for desc in cur.description]
            return dict(zip(cols, row))

@app.put("/events/{event_id}")
def update_event(event_id: int, event: EventUpdate):
    fields = {k: v for k, v in event.model_dump().items() if v is not None}
    if not fields:
        raise HTTPException(status_code=400, detail="No fields to update")
    if "payload" in fields:
        fields["payload"] = json.dumps(fields["payload"])
    set_clause = ", ".join(f"{k} = %s" for k in fields)
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"UPDATE events SET {set_clause} WHERE id = %s RETURNING *",
                (*fields.values(), event_id),
            )
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Event not found")
            cols = [desc[0] for desc in cur.description]
            return dict(zip(cols, row))

@app.delete("/events/{event_id}", status_code=204)
def delete_event(event_id: int):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM events WHERE id = %s RETURNING id", (event_id,))
            if not cur.fetchone():
                raise HTTPException(status_code=404, detail="Event not found")