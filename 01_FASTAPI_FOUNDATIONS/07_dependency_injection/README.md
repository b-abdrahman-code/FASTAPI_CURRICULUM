# 07 — Dependency Injection

Dependencies let you write a piece of logic once and reuse it across many
routes. FastAPI calls the dependency function, resolves *its* parameters
(query params, headers, other dependencies), and injects the result into
your route — automatically.

## The problem it solves

Without dependencies, shared logic gets copy-pasted:

```python
# ❌ Auth check repeated in every route
@app.get("/me")
def get_me(x_token: str = Header(None)):
    if not x_token or x_token not in users:
        raise HTTPException(401, "Invalid token")
    ...

@app.get("/protected")
def protected(x_token: str = Header(None)):
    if not x_token or x_token not in users:
        raise HTTPException(401, "Invalid token")
    ...
```

With a dependency, the logic lives in one place and every route that needs it
just declares `Depends(get_current_user)`:

```python
# ✅ Defined once, reused everywhere
def get_current_user(x_token: str = Header(None)):
    if not x_token or x_token not in users:
        raise HTTPException(401, "Invalid token")
    return users[x_token]

@app.get("/me")
def get_me(user = Depends(get_current_user)): ...

@app.get("/protected")
def protected(user = Depends(get_current_user)): ...
```

## How Depends() works

`Depends(fn)` tells FastAPI:
1. Call `fn` before the route runs
2. Resolve `fn`'s own parameters the same way it resolves route parameters
3. Pass the return value into the route as the argument

```python
from fastapi import Depends

def get_current_user(x_token: Optional[str] = Header(None)):
    ...
    return {"id": 1, "name": "Alice"}

@app.get("/me")
def get_me(user: dict = Depends(get_current_user)):
    return user   # user is already resolved and validated
```

FastAPI reads `X-Token` from the request header, passes it to
`get_current_user`, and injects whatever it returns.

## Class-based dependencies

A class works as a dependency too — FastAPI calls `__init__` and injects
the instance. This is cleaner than a function when the dependency has
multiple parameters:

```python
class Pagination:
    def __init__(
        self,
        skip:  int = Query(0,  ge=0),
        limit: int = Query(10, ge=1, le=50),
    ):
        self.skip = skip
        self.limit = limit

@app.get("/items")
def list_items(pagination: Pagination = Depends(Pagination)):
    return fake_items[pagination.skip : pagination.skip + pagination.limit]
```

`GET /items?skip=20&limit=5` → `pagination.skip = 20`, `pagination.limit = 5`

## Multiple dependencies in one route

A route can declare as many dependencies as it needs — they are resolved
independently and in parallel:

```python
@app.get("/items/search")
def search_items(
    pagination: Pagination = Depends(Pagination),
    filters:    ItemFilter  = Depends(ItemFilter),
):
    ...
```

## Nested dependencies

Dependencies can depend on other dependencies. FastAPI builds the full chain
and resolves everything in the right order:

```python
def get_current_user(x_token: str = Header(None)):
    ...
    return user

def require_admin(user: dict = Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(403, "Admin access required")
    return user

@app.delete("/items/{item_id}")
def delete_item(item_id: int, admin: dict = Depends(require_admin)):
    ...
```

The chain: `delete_item` → `require_admin` → `get_current_user`  
FastAPI resolves it automatically, left to right.

## yield dependencies — setup and teardown

Use `yield` instead of `return` when the dependency needs to do something
*after* the route finishes. The most common real-world case is a database
session:

```python
def get_fake_db():
    db = open_connection()   # setup
    try:
        yield db             # route runs here with `db` injected
    finally:
        db.close()           # teardown — always runs, even on error
```

```python
@app.get("/db-check")
def db_check(db = Depends(get_fake_db)):
    return {"connected": db.connected}
```

Everything before `yield` runs before the route. Everything after `yield`
(inside `finally`) runs after the response is sent. The route receives
whatever was yielded.

## When to use each style

| Style | Use when |
|-------|----------|
| Function dependency | Simple logic, single return value |
| Class dependency | Multiple configurable parameters (pagination, filters) |
| Nested dependency | Building on top of another dependency (auth + permission) |
| `yield` dependency | Needing cleanup after the route (DB sessions, file handles) |

## What happens end to end

```
GET /protected  (X-Token: secret-token)
  └─ FastAPI sees Depends(get_current_user)
  └─ reads X-Token header → "secret-token"
  └─ looks up fake_users["secret-token"] → {"id": 1, "name": "Alice", "role": "admin"}
  └─ injects the user dict into protected_route()
  └─ returns {"message": "Hello Alice, you have access!", "role": "admin"}

GET /protected  (no header)
  └─ FastAPI calls get_current_user → x_token is None
  └─ raises HTTPException(401, "Invalid or missing X-Token header")
  └─ route function is never called
```

## Key takeaways

- `Depends(fn)` calls `fn`, resolves its parameters, and injects the result
- Dependencies can have their own parameters (query, header, body) — FastAPI handles them
- Class dependencies are cleaner when multiple params belong together
- Nest dependencies to build permission layers on top of auth
- `yield` dependencies handle setup and teardown in one place

---

*Next: `08_routers` — splitting a growing app into multiple files using
`APIRouter`, tags, and prefixes.*