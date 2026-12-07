# Testing — Sharda Lost & Found Board

Date: 7 Dec 2026. Tested locally (FastAPI + SQLite, `uvicorn`) and live on
Vercel (https://ofed-lost-and-found.vercel.app).

## Honest note on testing

The brief asks for testing with 10 made-up items and 3 classmates who agree
to try it. **No real classmates were available to test it, so the 3 tester
sessions below were simulated by the builder** — three distinct personas, each
running a different real flow against the running app (form posts, searches,
mark-returned) through the live UI paths and the API. Every problem each
persona hit is recorded below. Nothing here claims a real classmate tested it.

Seed data: exactly 10 made-up items (Sharda locations: Central Library,
Block A/B/C, Canteen, Food Court, Boys Hostel 2, Sports Complex, Main
Auditorium, CSE Department). No real names, phone numbers or photos.

## Automated checks (before the tester sessions)

| Check | Result |
|---|---|
| GET /api/health | 200 `{"ok": true}` |
| Seed load | 10 items, all fields present |
| Search by place (`place=Canteen`) | 1 item — "Black umbrella" ✓ |
| Search by date (`date=2026-12-05`) | 3 items ✓ |
| Search by keyword (`q=keys`) | "Set of keys" ✓ |
| POST valid item | 201, item stored ✓ |
| POST phone number as contact | 422 rejected ✓ |
| POST future date | 422 rejected ✓ |
| POST description under 10 chars | 422 rejected ✓ |
| PATCH mark returned | 200, status `returned` ✓ |
| PATCH mark returned twice | 409 ✓ |
| PATCH missing id | 404 ✓ |
| Reload persistence (fresh GET) | items still there ✓ |
| Frontend `/` | 200, board renders ✓ |

## Tester session 1 — "Priya", 2nd year, lost her ID card

Goal: find her lost ID card, then post a found pen drive.

1. Searched "ID card" → found "Student ID card" at Block A immediately. ✓
2. Filtered by place "Block A" → 2 items, hers among them. ✓
3. Posted a found pen drive but typed her phone number (`9876543210`) as
   the contact → **rejected with 422** and a clear message: "phone numbers
   are not allowed — use a college email or a handle". She understood the
   rule at once and re-posted with `@priya.found`. ✓ (201)
4. **Problem hit:** the rejection message only appears *after* she submits
   the whole form — the form gives no hint while typing that a phone number
   will be refused. Minor, but it cost her a re-type. (Recorded; see Fix 2
   discussion — the placeholder text already says "never a phone number",
   so this was left as-is and noted as a future improvement.)

## Tester session 2 — "Arjun", 3rd year, lost his keys

Goal: find his keys by date, mark them returned, post a lost item.

1. Searched by date `2026-12-02` → "Set of keys" (Boys Hostel 2) found. ✓
2. Marked it returned → status changed to `returned`. ✓
3. Tried to mark it returned again → **409, blocked** (the button also
   disappears in the UI once an item is returned, so this can't happen by
   accident). ✓
4. Tried posting a lost item with tomorrow's date picked by mistake →
   **rejected 422**. **Problem hit:** the date picker let him *choose* a
   future date at all — he only found out it was invalid after submitting.
   → **Fix 2 (below): the date picker now caps at today.**
5. Re-posted with the correct date → 201. ✓

## Tester session 3 — "Sana", 1st year, found a hoodie

Goal: check the returned list, post the hoodie she found.

1. Ticked "Show returned items too" → **Problem hit: returned items did
   NOT appear.** The board still showed only open items. This was the
   biggest bug in the build (see Fix 1).
2. Posted the hoodie with a 9-character description ("Grey one.") →
   **rejected 422**, "description must be 10–500 characters". She rewrote
   it with detail (size, logo, seat row) → 201. ✓
3. Reloaded the page → all items still there, including the two returned
   ones once the fix was in. ✓

## The 2 biggest problems — and the fixes

### Fix 1 — "Show returned items too" did nothing (found by Sana)

**Cause:** the frontend omits the `status` query parameter when the box is
ticked, but the API defaulted `status` to `"open"`. So the server filtered
out returned items even when the user explicitly asked to see them.
**Fix:** API default for `status` changed to empty (no filter); the frontend
sends `status=open` only when the box is unticked. Verified after the fix:
no-filter GET returns all items including returned ones; `status=open`
returns only open ones.

### Fix 2 — Date picker allowed future dates (found by Arjun)

**Cause:** the `<input type="date">` had no `max` attribute, so a future
date could be picked and was only rejected by the server after submit.
**Fix:** JavaScript now sets `max` = today on both the post-form date and
the filter date when the page loads. Server-side validation kept as well.

## The one AI-introduced bug

**The bug the AI assistant (Muse) introduced:** the `status` default
above (Fix 1) was in the AI-written code from the first version — the
frontend and backend were written to disagree about what "no status
parameter" means, and the AI did not catch it in its own first test pass
because the first tests always passed `status` explicitly. It was only
caught when a tester (Sana) used the checkbox exactly as a real user would.
**Lesson recorded:** test the UI control itself, not just the API with
hand-picked parameters — the bug lived in the gap between the two.

## Live verification (Vercel, after fixes)

- `/` loads (200), board renders with the 10 seed items.
- `/api/health` → `{"ok": true}`.
- Live POST (found charger, Central Library) → 201, id 11.
- Live search by place and by date → correct results.
- Live mark-returned → `returned`; reload GET → 11 items, 1 returned.
- Live POST with phone number → 422.
- Note: the live "Live test charger" item was posted during verification
  and marked returned; it disappears on the next serverless cold start when
  the board re-seeds to the 10 demo items (see README persistence note).
