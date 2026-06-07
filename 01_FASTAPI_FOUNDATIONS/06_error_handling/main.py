from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.exception_handlers import http_exception_handler
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI(
    title="Error Handling",
    description="Learn how to return proper, predictable errors in FastAPI.",
    version="0.6.0",
)


# ── In-memory store ───────────────────────────────────────────────────────────
items: dict[int, dict] = {
    1: {"id": 1, "name": "Laptop",  "price": 999.99},
    2: {"id": 2, "name": "Phone",   "price": 499.99},
    3: {"id": 3, "name": "Monitor", "price": 299.99},
}
next_id = 4


# ── Custom exception classes ──────────────────────────────────────────────────
# Defining your own exception types keeps business-logic errors separate from
# HTTP concerns. The route raises a domain error; the handler decides the
# status code and message format.

class ItemNotFoundError(Exception):
    def __init__(self, item_id: int):
        self.item_id = item_id

class DuplicateItemError(Exception):
    def __init__(self, name: str):
        self.name = name


# ── Exception handlers ────────────────────────────────────────────────────────
# @app.exception_handler() catches the exception anywhere in the app and
# returns a consistent JSON response. The shape of the error body is up to you.

@app.exception_handler(ItemNotFoundError)
def item_not_found_handler(request: Request, exc: ItemNotFoundError):
    return JSONResponse(
        status_code=404,
        content={
            "error": "item_not_found",
            "message": f"Item {exc.item_id} does not exist",
        },
    )

@app.exception_handler(DuplicateItemError)
def duplicate_item_handler(request: Request, exc: DuplicateItemError):
    return JSONResponse(
        status_code=409,
        content={
            "error": "duplicate_item",
            "message": f"An item named '{exc.name}' already exists",
        },
    )


# ── Pydantic model ────────────────────────────────────────────────────────────
class ItemCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., gt=0)


# ── Routes ────────────────────────────────────────────────────────────────────

# HTTPException is the quickest way to return an error.
# `detail` is the message sent to the caller.
@app.get("/items/{item_id}")
def get_item(item_id: int):
    if item_id not in items:
        raise ItemNotFoundError(item_id)     # handled by exception_handler above
    return items[item_id]


@app.get("/items")
def list_items():
    return {"total": len(items), "items": list(items.values())}


@app.post("/items", status_code=201)
def create_item(item: ItemCreate):
    global next_id

    # 409 Conflict — the resource already exists
    existing_names = [i["name"].lower() for i in items.values()]
    if item.name.lower() in existing_names:
        raise DuplicateItemError(item.name)

    record = {"id": next_id, "name": item.name, "price": item.price}
    items[next_id] = record
    next_id += 1
    return record


@app.put("/items/{item_id}")
def update_item(item_id: int, item: ItemCreate):
    if item_id not in items:
        # HTTPException is fine for simple, one-off errors that don't need
        # a custom class — raise it inline instead of creating a handler.
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    items[item_id].update({"name": item.name, "price": item.price})
    return items[item_id]


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int):
    if item_id not in items:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    del items[item_id]


# ── Validation error example ─────────────────────────────────────────────────
# FastAPI returns 422 automatically when a query param or body fails validation.
# You do not need to raise anything manually — this route just demonstrates it.
# Try: GET /items/search?min_price=-5  →  422 Unprocessable Entity
@app.get("/items/search")
def search_items(
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
):
    # Manual business-logic check — a 400 means the *combination* is wrong,
    # even if each individual value is technically valid.
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(
            status_code=400,
            detail="min_price cannot be greater than max_price",
        )
    results = list(items.values())
    if min_price is not None:
        results = [i for i in results if i["price"] >= min_price]
    if max_price is not None:
        results = [i for i in results if i["price"] <= max_price]
    return {"results": results}