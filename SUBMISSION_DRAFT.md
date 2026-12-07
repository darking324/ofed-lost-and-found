# OfEd Brief 1 — Submission Draft: Sharda Lost & Found Board

Live app: https://ofed-lost-and-found.vercel.app
Repo: https://github.com/darking324/ofed-lost-and-found

## 1 What I did

I built a working lost-and-found board for Sharda University. Students can
post lost or found items, search the board, and mark an item returned when it
reaches its owner. It is a real full-stack app: a FastAPI backend with a
SQLite database behind its own REST API, and a plain HTML/CSS/JavaScript
frontend. It is deployed live on Vercel and the code is public on GitHub. All
items on the board are made up — no real names, phone numbers or photos
anywhere. Contact is by college email or a handle (for example `@yourhandle`);
the app refuses anything that looks like a phone number.

## 2 Steps

First, I wrote down what the board must do: post a lost or found item (what,
where, when, and a contact method that is not a phone number), list and
search items, and mark an item returned. I chose the stack for speed and for
a real database: FastAPI with SQLite, and a small static frontend that talks
to the API with `fetch`. Next I built the API — list/search with filters for
keyword, type, place, date and status; create with server-side validation of
every field; and a mark-returned endpoint that refuses an item that is
already returned. Then I built the page: a post form, filter controls, and
item cards with a "Mark returned" button. I seeded the database with 10
made-up items across real campus places — Central Library, Block A, the
canteen, the sports complex, the hostels and more. Finally I tested it, fixed
the two biggest problems the testing found, deployed it to Vercel, and
verified the live site end to end.

## 3 Results

The board works end to end, locally and live. It opens with the 10 seed
items. Posting works: a valid item returns 201 and appears on the board at
once. Search works by keyword ("keys" finds the set of keys), by place
(Canteen finds the black umbrella) and by date (2026-12-05 finds 3 items).
Marking an item returned works, and a second attempt is blocked with a 409.
Validation works: a phone number as contact, a future date, or a description
under 10 characters are all rejected with a clear message. Items survive a
page reload — a fresh GET returns the same list. I tested it in three
simulated tester sessions (see TESTING.md): Priya finding her ID card, Arjun
finding his keys by date, and Sana checking the returned list. Honest note:
no real classmates were available, so I ran the three sessions myself as
three different personas, using the app exactly as each of them would. The
sessions found two real problems, both fixed: the "Show returned items too"
checkbox did nothing, and the date picker allowed future dates. One honest
limitation: on Vercel the database lives in `/tmp`, which does not survive a
cold start, so posted items can vanish when the instance restarts and the
board re-seeds to the 10 demo items. Locally, storage is fully persistent.

## 4 Advanced (semester 5+ only)

I did the Advanced step. Data sits behind my own small API with a SQLite
database — nothing is kept in localStorage. Search works by place and by
date, not just by keyword. Every field is validated on the server with
Pydantic: type must be lost or found; title 3–80 characters; description
10–500 characters; category and place must come from fixed lists; date must
not be in the future; the contact method must be an email or an `@handle`,
and a phone-number pattern is rejected outright. The API also guards state
changes: marking an already-returned item returns 409, and an unknown id
returns 404.

## 5 What I learned and what I'd change

I learned that the bug usually lives in the gap between the frontend and the
backend, not inside either one. My "show returned items" bug was exactly
that: the frontend and the API disagreed about what an omitted `status`
parameter meant, and my first tests missed it because I always passed the
parameter by hand. Testing the actual control, the way a user would click it,
caught it. If I had more time I would move the database to a hosted Postgres
so posts survive cold starts, add a photo upload with a blur option for
privacy, and get three real classmates to test it instead of simulating the
sessions myself.

## 6 AI-use note

I used Muse (an AI coding assistant) as a pair programmer: it wrote the first draft of the backend, the frontend and the tests, and I read, ran and fixed every line it produced. I checked the API myself with curl (seed load, all three search filters, valid and invalid posts, mark-returned and its 409/404 cases) and verified the live deployment the same way. The AI introduced one genuine bug — the "show returned items" default described in TESTING.md — which I found through tester-style testing and fixed myself.
