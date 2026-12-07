import os
import re
import sqlite3
from datetime import date, datetime
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, field_validator

# ---------------------------------------------------------------------------
# Database: SQLite. Locally ./data/lostfound.db; on Vercel serverless /tmp.
# NOTE (honest limitation, also in README): Vercel serverless instances are
# stateless, so /tmp does not persist across cold starts. Items survive a
# page reload while the instance is warm, and the board is re-seeded with the
# 10 demo items whenever the database file is empty. Run locally (or on any
# always-on host) for fully persistent storage.
# ---------------------------------------------------------------------------
DB_PATH = Path("/tmp/lostfound.db") if os.environ.get("VERCEL") else Path(__file__).resolve().parent.parent / "data" / "lostfound.db"

CATEGORIES = ["ID Card", "Electronics", "Stationery", "Clothing", "Accessories", "Books", "Keys", "Other"]
LOCATIONS = [
    "Central Library",
    "Block A",
    "Block B",
    "Block C",
    "Canteen",
    "Food Court",
    "Boys Hostel 2",
    "Girls Hostel 1",
    "Sports Complex",
    "Main Auditorium",
    "CSE Department",
    "Sharda Hospital Gate",
    "Other",
]

# 10 made-up seed items. No real names, phone numbers or photos.
SEED_ITEMS = [
    {"type": "lost", "title": "Blue water bottle", "description": "1-litre steel bottle, blue with a black cap and a small dent near the base.", "category": "Accessories", "location": "Central Library", "date": "2026-12-04", "contact_name": "Aarav (finder desk)", "contact_method": "@sharda.lostdesk"},
    {"type": "found", "title": "Student ID card", "description": "ID card in a transparent holder, photo side facing down. Owner's name starts with 'K'.", "category": "ID Card", "location": "Block A", "date": "2026-12-05", "contact_name": "Meera (library desk)", "contact_method": "library.desk@sharda.example"},
    {"type": "lost", "title": "Scientific calculator", "description": "Black Casio fx-991ES Plus, with a small sticker of a rocket on the back.", "category": "Electronics", "location": "CSE Department", "date": "2026-12-03", "contact_name": "Kabir", "contact_method": "@kabir.finds"},
    {"type": "found", "title": "Black umbrella", "description": "Foldable black umbrella with a wooden handle, left near the entrance.", "category": "Accessories", "location": "Canteen", "date": "2026-12-05", "contact_name": "Anaya", "contact_method": "@anaya.sharda"},
    {"type": "lost", "title": "Wireless earbuds", "description": "White earbuds in a white charging case, right earbud has a tiny scratch.", "category": "Electronics", "location": "Sports Complex", "date": "2026-12-06", "contact_name": "Rohan (sports desk)", "contact_method": "sports.desk@sharda.example"},
    {"type": "found", "title": "Red spiral notebook", "description": "A5 red notebook with handwritten maths notes and a doodle of a cat on the cover.", "category": "Stationery", "location": "Block C", "date": "2026-12-04", "contact_name": "Priya", "contact_method": "@priya.notes"},
    {"type": "lost", "title": "Set of keys", "description": "Three keys on a green keyring with a small metal guitar charm.", "category": "Keys", "location": "Boys Hostel 2", "date": "2026-12-02", "contact_name": "Arjun", "contact_method": "@arjun.keys"},
    {"type": "found", "title": "Grey hoodie", "description": "Grey hooded sweatshirt, size M, with a faded university logo on the chest.", "category": "Clothing", "location": "Main Auditorium", "date": "2026-12-06", "contact_name": "Sana", "contact_method": "sana.hoodie@sharda.example"},
    {"type": "lost", "title": "Spectacles in a brown case", "description": "Round-frame spectacles in a brown hard case, prescription lenses.", "category": "Accessories", "location": "Food Court", "date": "2026-12-05", "contact_name": "Dev", "contact_method": "@dev.frames"},
    {"type": "found", "title": "Python textbook", "description": "'Python Crash Course' paperback, with a bookmark at chapter 9 and notes in pencil.", "category": "Books", "location": "Block B", "date": "2026-12-03", "contact_name": "Ishita", "contact_method": "@ishita.reads"},
]

PHONE_LIKE = re.compile(r"(\+?\d[\d\s\-()]{7,}\d)")


def get_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL CHECK (type IN ('lost','found')),
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            location TEXT NOT NULL,
            date TEXT NOT NULL,
            contact_name TEXT,
            contact_method TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open','returned')),
            created_at TEXT NOT NULL,
            returned_at TEXT
        )"""
    )
    if conn.execute("SELECT COUNT(*) FROM items").fetchone()[0] == 0:
        now = datetime.utcnow().isoformat()
        for s in SEED_ITEMS:
            conn.execute(
                "INSERT INTO items (type,title,description,category,location,date,contact_name,contact_method,status,created_at) VALUES (?,?,?,?,?,?,?,?, 'open', ?)",
                (s["type"], s["title"], s["description"], s["category"], s["location"], s["date"], s["contact_name"], s["contact_method"], now),
            )
        conn.commit()
    return conn


class ItemIn(BaseModel):
    type: str
    title: str
    description: str
    category: str
    location: str
    date: str
    contact_name: str = ""
    contact_method: str

    @field_validator("type")
    @classmethod
    def _type(cls, v):
        v = v.strip().lower()
        if v not in ("lost", "found"):
            raise ValueError("type must be 'lost' or 'found'")
        return v

    @field_validator("title")
    @classmethod
    def _title(cls, v):
        v = v.strip()
        if not 3 <= len(v) <= 80:
            raise ValueError("title must be 3-80 characters")
        return v

    @field_validator("description")
    @classmethod
    def _desc(cls, v):
        v = v.strip()
        if not 10 <= len(v) <= 500:
            raise ValueError("description must be 10-500 characters")
        return v

    @field_validator("category")
    @classmethod
    def _cat(cls, v):
        if v not in CATEGORIES:
            raise ValueError(f"category must be one of: {', '.join(CATEGORIES)}")
        return v

    @field_validator("location")
    @classmethod
    def _loc(cls, v):
        if v not in LOCATIONS:
            raise ValueError("pick a campus location from the list")
        return v

    @field_validator("date")
    @classmethod
    def _date(cls, v):
        try:
            d = date.fromisoformat(v)
        except ValueError:
            raise ValueError("date must be YYYY-MM-DD")
        if d > date.today():
            raise ValueError("date cannot be in the future")
        return v

    @field_validator("contact_name")
    @classmethod
    def _cname(cls, v):
        v = (v or "").strip()
        if len(v) > 40:
            raise ValueError("contact name must be at most 40 characters")
        if PHONE_LIKE.search(v):
            raise ValueError("no phone numbers allowed anywhere")
        return v

    @field_validator("contact_method")
    @classmethod
    def _cmethod(cls, v):
        v = v.strip()
        if not 3 <= len(v) <= 80:
            raise ValueError("contact method must be 3-80 characters")
        if PHONE_LIKE.search(v):
            raise ValueError("phone numbers are not allowed — use a college email or a handle (e.g. @yourhandle)")
        if "@" not in v:
            raise ValueError("contact method must be an email address or a handle starting with @")
        return v


def row_to_dict(r):
    return dict(r)


app = FastAPI(title="Sharda Lost & Found Board")


@app.get("/api/health")
def health():
    return {"ok": True}


@app.get("/api/items")
def list_items(
    q: str = Query("", max_length=100),
    type: str = Query(""),
    place: str = Query(""),
    date_: str = Query("", alias="date"),
    status: str = Query(""),
):
    conn = get_db()
    sql = "SELECT * FROM items WHERE 1=1"
    params: list = []
    if status in ("open", "returned"):
        sql += " AND status = ?"
        params.append(status)
    if type in ("lost", "found"):
        sql += " AND type = ?"
        params.append(type)
    if place:
        sql += " AND location = ?"
        params.append(place)
    if date_:
        sql += " AND date = ?"
        params.append(date_)
    if q:
        sql += " AND (title LIKE ? OR description LIKE ?)"
        params += [f"%{q}%", f"%{q}%"]
    sql += " ORDER BY date DESC, id DESC"
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [row_to_dict(r) for r in rows]


@app.post("/api/items", status_code=201)
def create_item(item: ItemIn):
    conn = get_db()
    cur = conn.execute(
        "INSERT INTO items (type,title,description,category,location,date,contact_name,contact_method,status,created_at) VALUES (?,?,?,?,?,?,?,?, 'open', ?)",
        (item.type, item.title, item.description, item.category, item.location, item.date, item.contact_name, item.contact_method, datetime.utcnow().isoformat()),
    )
    conn.commit()
    new_id = cur.lastrowid
    row = conn.execute("SELECT * FROM items WHERE id = ?", (new_id,)).fetchone()
    conn.close()
    return row_to_dict(row)


@app.patch("/api/items/{item_id}/return")
def mark_returned(item_id: int):
    conn = get_db()
    row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    if row is None:
        conn.close()
        raise HTTPException(404, "item not found")
    if row["status"] == "returned":
        conn.close()
        raise HTTPException(409, "item is already marked returned")
    conn.execute("UPDATE items SET status='returned', returned_at=? WHERE id=?", (datetime.utcnow().isoformat(), item_id))
    conn.commit()
    row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    conn.close()
    return row_to_dict(row)


@app.get("/api/meta")
def meta():
    return {"categories": CATEGORIES, "locations": LOCATIONS}


# Serve the static frontend from the function itself. On Vercel the Python
# function handles all routes, so the SPA files must be served here.
from fastapi.staticfiles import StaticFiles

app.mount("/", StaticFiles(directory=Path(__file__).resolve().parent.parent, html=True), name="static")
