from fastapi import FastAPI, Depends, HTTPException, Header, Query
from typing import Optional

app = FastAPI(
    title="Dependency Injection",
    description="Learn how to reuse logic across routes with FastAPI's dependency system.",
    version="0.7.0",
)


# ── In-memory data ────────────────────────────────────────────────────────────
fake_items = [{"id": i, "name": f"Item {i}", "price": round(i * 4.99, 2)} for i in range(1, 101)]
fake_users = {
    "secret-token":  {"id": 1, "name": "Alice", "role": "admin"},
    "reader-token":  {"id": 2, "name": "Bob",   "role": "reader"},
}


# ── Function dependency ───────────────────────────────────────────────────────
# A plain function becomes a dependency when passed to Depends().
# FastAPI calls it, resolves its own parameters (query params, headers, etc.),
# and injects the return value into the route function.
def get_current_user(x_token: Optional[str] = Header(None)):
    if not x_token or x_token not in fake_users:
        raise HTTPException(status_code=401, detail="Invalid or missing X-Token header")
    return fake_users[x_token]


# ── Permission check built on top of get_current_user ────────────────────────
# Dependencies can depend on other dependencies — FastAPI resolves the whole
# chain automatically. require_admin calls get_current_user under the hood.
def require_admin(user: dict = Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user


# ── Class-based dependency (pagination) ──────────────────────────────────────
# A class works as a dependency too — FastAPI calls __init__ and injects the
# instance. Useful when the dependency has multiple configurable parameters.
class Pagination:
    def __init__(
        self,
        skip: int = Query(0, ge=0, description="Items to skip"),
        limit: int = Query(10, ge=1, le=50, description="Max items to return"),
    ):
        self.skip = skip
        self.limit = limit


# ── Class-based dependency (search filter) ───────────────────────────────────
# Another class dependency — shows the pattern works for any shared params,
# not just pagination.
class ItemFilter:
    def __init__(
        self,
        min_price: Optional[float] = Query(None, ge=0),
        max_price: Optional[float] = Query(None, ge=0),
    ):
        self.min_price = min_price
        self.max_price = max_price


# ── Routes ───────────────────────────────────────────────────────────────────

# Depends(Pagination) — FastAPI instantiates Pagination, resolves skip and
# limit from the query string, and passes the object in.
@app.get("/items")
def list_items(pagination: Pagination = Depends(Pagination)):
    page = fake_items[pagination.skip : pagination.skip + pagination.limit]
    return {"skip": pagination.skip, "limit": pagination.limit, "results": page}


# Two dependencies in one route — both are resolved independently.
@app.get("/items/search")
def search_items(
    pagination: Pagination = Depends(Pagination),
    filters: ItemFilter = Depends(ItemFilter),
):
    results = fake_items
    if filters.min_price is not None:
        results = [i for i in results if i["price"] >= filters.min_price]
    if filters.max_price is not None:
        results = [i for i in results if i["price"] <= filters.max_price]
    page = results[pagination.skip : pagination.skip + pagination.limit]
    return {"count": len(page), "results": page}


# get_current_user is called by FastAPI before the route runs.
# If the token is missing or wrong, a 401 is raised before get_me() is called.
@app.get("/me")
def get_me(user: dict = Depends(get_current_user)):
    return user


# Any route that needs a valid token just adds the same Depends(get_current_user).
# No copy-pasting the auth logic — it lives in one place.
@app.get("/protected")
def protected_route(user: dict = Depends(get_current_user)):
    return {"message": f"Hello {user['name']}, you have access!", "role": user["role"]}


# Nested dependency — require_admin calls get_current_user internally.
# The route only declares what it directly needs.
@app.delete("/items/{item_id}")
def delete_item(item_id: int, admin: dict = Depends(require_admin)):
    return {"message": f"Item {item_id} deleted by {admin['name']}"}


# ── yield dependency (setup / teardown) ──────────────────────────────────────
# Use `yield` when the dependency needs to do something *after* the route
# finishes — the most common example is a database session.
# Code before yield = setup; code after yield = teardown.
# The route receives whatever was yielded.
def get_fake_db():
    db = {"connected": True, "name": "fake-db"}    # pretend: open a connection
    try:
        yield db                                    # route runs here
    finally:
        db["connected"] = False                     # pretend: close the connection


@app.get("/db-check")
def db_check(db=Depends(get_fake_db)):
    return {"db_connected": db["connected"], "db_name": db["name"]}