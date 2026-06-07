from fastapi import FastAPI, Query
from typing import Optional

app = FastAPI(
    title="Query Parameters",
    description="Learn how query parameters work in FastAPI.",
    version="0.3.0",
)


# ── Fake in-memory dataset ────────────────────────────────────────────────────
# Each item has a name, category, and price so we have something meaningful
# to filter and search against without needing a real database.
fake_db = [
    {"id": i, "name": f"Item {i}", "category": "electronics" if i % 2 == 0 else "clothing", "price": round(i * 9.99, 2)}
    for i in range(1, 51)
]


# ── Query parameters with defaults (optional) ─────────────────────────────────
# Any function parameter that is NOT in the path string becomes a query param.
# Giving it a default value makes it optional — the caller can omit it.
# GET /items          → uses skip=0, limit=10  (defaults)
# GET /items?skip=20  → uses skip=20, limit=10
# GET /items?skip=0&limit=5 → first 5 items
@app.get("/items")
def list_items(skip: int = 0, limit: int = 10):
    return {
        "skip": skip,
        "limit": limit,
        "total": len(fake_db),
        "results": fake_db[skip : skip + limit],
    }


# ── Boolean query parameter ───────────────────────────────────────────────────
# FastAPI accepts "true"/"false", "1"/"0", "on"/"off" for bool params.
# GET /items/cheap?under_50=true
@app.get("/items/cheap")
def cheap_items(under_50: bool = True):
    threshold = 50 if under_50 else 100
    results = [i for i in fake_db if i["price"] < threshold]
    return {"threshold": threshold, "results": results}


# ── Required query parameter (no default) ────────────────────────────────────
# A parameter with no default is required. Omitting it returns a 422 error.
# GET /items/category?name=electronics
@app.get("/items/category")
def items_by_category(name: str):
    results = [i for i in fake_db if i["category"] == name.lower()]
    return {"category": name, "count": len(results), "results": results}


# ── Query() for validation rules ──────────────────────────────────────────────
# Query() lets you add constraints beyond just the type hint.
# ... as the first argument means the parameter is required (no default).
# min_length, max_length, ge (>=), le (<=) are all enforced automatically.
@app.get("/search")
def search(
    q: str = Query(..., min_length=2, max_length=50, description="Search term"),
    category: Optional[str] = Query(None, description="Filter by category"),
    min_price: Optional[float] = Query(None, ge=0, description="Minimum price"),
    max_price: Optional[float] = Query(None, ge=0, description="Maximum price"),
    limit: int = Query(10, ge=1, le=50, description="Max results to return"),
):
    results = fake_db

    # Each filter is only applied when the caller actually provides that param.
    if q:
        results = [i for i in results if q.lower() in i["name"].lower()]
    if category:
        results = [i for i in results if i["category"] == category.lower()]
    if min_price is not None:
        results = [i for i in results if i["price"] >= min_price]
    if max_price is not None:
        results = [i for i in results if i["price"] <= max_price]

    return {
        "query": q,
        "filters": {"category": category, "min_price": min_price, "max_price": max_price},
        "count": len(results[:limit]),
        "results": results[:limit],
    }


# ── Combining path and query parameters ──────────────────────────────────────
# Path parameters identify *which* resource; query parameters modify *how*
# it is returned. Both can appear in the same route.
# GET /items/5              → item 5, full detail
# GET /items/5?verbose=false → item 5, name and price only
@app.get("/items/{item_id}")
def get_item(item_id: int, verbose: bool = True):
    # item IDs in fake_db start at 1
    if item_id < 1 or item_id > len(fake_db):
        return {"error": f"No item with id {item_id}"}
    item = fake_db[item_id - 1]
    if not verbose:
        return {"name": item["name"], "price": item["price"]}
    return item