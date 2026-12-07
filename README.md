# Sharda Lost & Found Board

A lost-and-found board for Sharda University students — post a lost or found
item, search the board, and mark items returned when they reach their owner.

Built for **OfEd Campus Program, Brief 1** ("Build a lost-and-found board for
your college", Advanced step) by Abhishek Kumar, B.Tech CSE (AI & ML), Sharda
University.

- **Live:** https://ofed-lost-and-found.vercel.app
- **Stack:** FastAPI (Python) + SQLite, plain HTML/CSS/JS frontend. No
  no-code generators, no paid services.

## What it does

- Post a **lost** or **found** item: what it is, description, category,
  campus place, date, and a contact method.
- **Contact is a college email or a handle (e.g. `@yourhandle`) — never a
  phone number.** The API rejects anything that looks like a phone number.
- List and search items by keyword, by type (lost/found), **by place and by
  date**.
- **Mark an item returned** — returned items are greyed out and hidden unless
  "Show returned items too" is ticked.
- Items are stored in a real **SQLite database** behind the app's own REST
  API, so they survive a page reload.
- Every field is validated server-side: title 3–80 chars, description
  10–500 chars, category and place from fixed campus lists, date must not be
  in the future, contact must be an email or `@handle`.

## API

| Method | Endpoint | What it does |
|---|---|---|
| GET | `/api/health` | Health check |
| GET | `/api/meta` | Category + campus-place lists |
| GET | `/api/items?q=&type=&place=&date=&status=` | List/search items |
| POST | `/api/items` | Post an item (validated, 201) |
| PATCH | `/api/items/{id}/return` | Mark returned (409 if already returned, 404 if missing) |

## Run it locally

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn api.index:app --port 8000
# open http://localhost:8000
```

The database is created on first run at `data/lostfound.db` and seeded with
10 made-up demo items. To reset the demo data, delete `data/` and reload.

## Deploy

```bash
vercel deploy --prod --name ofed-lost-and-found
```

## What it does NOT do

- No accounts, no login, no passwords.
- No phone numbers, no photos, no real people's data — all demo items are
  made up.
- No notifications: owners must check the board or contact the poster via the
  email/handle shown.
- No moderation queue: anyone can post; the board trusts the campus.
- **Persistence note (honest limitation):** on Vercel the app runs as a
  serverless function and SQLite lives in `/tmp`, which does not survive a
  cold start. Items persist across reloads while the instance is warm, and
  the board re-seeds its 10 demo items whenever the database is empty. Run
  locally (or on any always-on host) for fully persistent storage. The fix
  for production would be a hosted database (e.g. Neon Postgres) — see
  `SUBMISSION_DRAFT.md`.

## Files

- `api/index.py` — FastAPI app, SQLite storage, validation, seed data
- `index.html`, `styles.css`, `app.js` — frontend
- `TESTING.md` — the 3 simulated tester sessions, the 2 fixes, the AI bug
- `SUBMISSION_DRAFT.md` — draft write-up for the OfEd submission
- `RECORDING_PLAN.md` — plan for the 1-minute screen recording
