# 08 — Routers & Project Structure

A single `main.py` with every route works fine for small projects, but becomes
hard to navigate as the API grows. `APIRouter` lets you split routes into
separate files and mount them all onto one app.

## Recommended project structure

```
app/
├── main.py            ← creates the FastAPI app, mounts routers
├── database.py        ← in-memory stores (or DB engine in real projects)
├── models.py          ← all Pydantic schemas (input + output)
└── routers/
    ├── __init__.py
    ├── users.py       ← user routes
    └── items.py       ← item routes
```

Each file has one clear job. `main.py` never touches route logic directly.

## APIRouter — a mini app

`APIRouter` works exactly like `FastAPI` for defining routes, but it is not
runnable on its own. It must be mounted onto the app with `include_router`.

```python
# routers/users.py
from fastapi import APIRouter

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/")          # becomes GET /users/
def list_users(): ...

@router.get("/{user_id}") # becomes GET /users/{user_id}
def get_user(user_id: int): ...
```

- `prefix="/users"` is prepended to every route in this file — no need to
  repeat `/users` on every decorator
- `tags=["Users"]` groups all these routes under a "Users" section in `/docs`

## Mounting routers in main.py

```python
# main.py
from fastapi import FastAPI
from app.routers import users, items

app = FastAPI(title="Structured API")

app.include_router(users.router)
app.include_router(items.router)
```

`include_router` is the only place `main.py` needs to know about each router.
Adding a new resource means creating a new router file and adding one line here.

## Sharing models across routers

Put all Pydantic schemas in `models.py` and import from there. Both routers
can use `UserOut` or `ItemCreate` without duplicating the class definition.

```python
# models.py
from pydantic import BaseModel, Field

class UserCreate(BaseModel):
    name: str = Field(..., min_length=2)
    email: str

class UserOut(BaseModel):
    id: int
    name: str
    email: str
```

```python
# routers/users.py
from app.models import UserCreate, UserOut
```

## Centralising data in database.py

In-memory stores (or a real database engine) live in `database.py`. Routers
import from there instead of each declaring their own module-level variable.

```python
# database.py
users_db: dict[int, dict] = {}
items_db: dict[int, dict] = {}
```

```python
# routers/users.py
from app.database import users_db
```

This means both routers always reference the same dict — no stale copies.

## Overriding prefix and tags at mount time

The prefix and tags on a router are defaults. You can override or extend them
in `include_router` without touching the router file:

```python
# add a version prefix to all user routes → /v1/users/...
app.include_router(users.router, prefix="/v1/users", tags=["Users v1"])
```

Useful for versioning an API without duplicating files.

## What the final URL looks like

| File | Decorator | Mounted prefix | Final URL |
|------|-----------|---------------|-----------|
| `routers/users.py` | `@router.get("/")` | `/users` | `GET /users/` |
| `routers/users.py` | `@router.get("/{user_id}")` | `/users` | `GET /users/{user_id}` |
| `routers/items.py` | `@router.post("/")` | `/items` | `POST /items/` |
| `main.py` | `@app.get("/")` | — | `GET /` |

## Running the structured app

```
uvicorn app.main:app --reload
```

- `app.main` — the `app` package, `main` module (`app/main.py`)
- `app` — the `FastAPI()` instance inside that module

## Key takeaways

- `APIRouter` defines routes; `include_router` mounts them onto the app
- `prefix` removes repetition; `tags` organises `/docs`
- `models.py` holds all schemas so routers never duplicate Pydantic classes
- `database.py` (or equivalent) is the single source of truth for shared data
- `main.py` only creates the app and mounts routers — no route logic

---

*Next: `09_middleware` — running code before and after every request for logging,
timing, and request-level processing.*
