from fastapi import FastAPI, Query
from pydantic import BaseModel
from typing import List, Optional
import base64

app = FastAPI()

# Fake dataset
items = [{"id": i, "name": f"Item {i:03d}", "price": i * 5} for i in range(1, 201)]

class PaginatedResponse(BaseModel):
    items: List[dict]
    total: int
    skip: int
    limit: int
    has_more: bool

# --- Offset/Limit pagination ---
@app.get("/items", response_model=PaginatedResponse)
def list_items(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
):
    total = len(items)
    page = items[skip : skip + limit]
    return {
        "items": page,
        "total": total,
        "skip": skip,
        "limit": limit,
        "has_more": skip + limit < total,
    }

# --- Cursor-based pagination ---
def encode_cursor(item_id: int) -> str:
    return base64.b64encode(str(item_id).encode()).decode()

def decode_cursor(cursor: str) -> int:
    return int(base64.b64decode(cursor).decode())

@app.get("/items/cursor")
def list_items_cursor(
    cursor: Optional[str] = None,
    limit: int = Query(10, ge=1, le=100),
):
    start_id = decode_cursor(cursor) if cursor else 0
    page = [i for i in items if i["id"] > start_id][:limit]
    next_cursor = encode_cursor(page[-1]["id"]) if len(page) == limit else None
    return {"items": page, "next_cursor": next_cursor}
