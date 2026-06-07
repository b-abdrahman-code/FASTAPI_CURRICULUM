# 06 — Error Handling

Proper error handling makes your API predictable. Instead of crashing with a
`500 Internal Server Error` or silently returning wrong data, you return a clear
error with the right status code and a useful message.

## HTTPException — the quick way

`HTTPException` is the simplest tool. Import it from `fastapi` and `raise` it
anywhere in a route:

```python
from fastapi import HTTPException

@app.get("/items/{item_id}")
def get_item(item_id: int):
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Item not found")
    return items[item_id]
```

FastAPI catches it and returns:

```json
{"detail": "Item not found"}
```

with the status code you specified. The key is always `"detail"` for
`HTTPException` responses.

## Common status codes

| Code | Name | When to use |
|------|------|-------------|
| 400 | Bad Request | The client sent something logically wrong (e.g. `min_price > max_price`) |
| 401 | Unauthorized | The request needs authentication |
| 403 | Forbidden | Authenticated but not allowed |
| 404 | Not Found | The resource does not exist |
| 409 | Conflict | Would create a duplicate (e.g. same name already exists) |
| 422 | Unprocessable Entity | Validation failed — FastAPI raises this automatically |
| 500 | Internal Server Error | Unexpected crash — you never raise this manually |

## Custom exception classes

For domain-level errors it is cleaner to define your own exception class and
register a handler for it. The route raises a business-logic error; the handler
decides the HTTP details:

```python
class ItemNotFoundError(Exception):
    def __init__(self, item_id: int):
        self.item_id = item_id

@app.exception_handler(ItemNotFoundError)
def item_not_found_handler(request: Request, exc: ItemNotFoundError):
    return JSONResponse(
        status_code=404,
        content={
            "error": "item_not_found",
            "message": f"Item {exc.item_id} does not exist",
        },
    )
```

Now the route reads like pure Python — no HTTP knowledge needed at the point
where the error is raised:

```python
@app.get("/items/{item_id}")
def get_item(item_id: int):
    if item_id not in items:
        raise ItemNotFoundError(item_id)   # clean, no status codes here
    return items[item_id]
```

## HTTPException vs custom exception classes

| | `HTTPException` | Custom exception + handler |
|-|-----------------|---------------------------|
| Best for | Simple one-off errors | Errors that appear in many routes |
| Response shape | Always `{"detail": "..."}` | You control the exact shape |
| HTTP knowledge in route | Yes — you pick the status code | No — the handler owns that |
| Reusability | Copy-paste the raise | Raise anywhere, handled once |

A good rule of thumb: if you raise the same error in more than one place, make
it a custom exception.

## Controlling the error response body

With `HTTPException` the body is always `{"detail": "..."}`. With a custom
handler you return a `JSONResponse` and choose whatever shape you want:

```python
@app.exception_handler(DuplicateItemError)
def duplicate_item_handler(request: Request, exc: DuplicateItemError):
    return JSONResponse(
        status_code=409,
        content={
            "error": "duplicate_item",
            "message": f"An item named '{exc.name}' already exists",
        },
    )
```

This makes errors consistent and machine-readable — the caller can check
`"error": "duplicate_item"` without parsing a human-readable string.

## 400 for bad combinations

`422` is raised automatically by FastAPI when a single field fails validation.
`400` is for cases where each individual value is valid but the *combination*
does not make sense:

```python
@app.get("/items/search")
def search_items(min_price: float = None, max_price: float = None):
    if min_price and max_price and min_price > max_price:
        raise HTTPException(
            status_code=400,
            detail="min_price cannot be greater than max_price",
        )
```

## 409 Conflict — preventing duplicates

When a `POST` would create a resource that already exists, return `409`:

```python
@app.post("/items", status_code=201)
def create_item(item: ItemCreate):
    existing_names = [i["name"].lower() for i in items.values()]
    if item.name.lower() in existing_names:
        raise DuplicateItemError(item.name)   # → 409
    ...
```

## What happens end to end

```
GET /items/99
  └─ item_id 99 not in items
  └─ raise ItemNotFoundError(99)
  └─ @app.exception_handler(ItemNotFoundError) catches it
  └─ returns JSONResponse(404, {"error": "item_not_found", "message": "Item 99 does not exist"})
```

```
POST /items  body: {"name": "Laptop", "price": 999}
  └─ "laptop" already in existing_names
  └─ raise DuplicateItemError("Laptop")
  └─ @app.exception_handler(DuplicateItemError) catches it
  └─ returns JSONResponse(409, {"error": "duplicate_item", "message": "..."})
```

## Key takeaways

- `raise HTTPException(status_code=..., detail=...)` for simple, one-off errors
- Custom exception classes + `@app.exception_handler` for reusable, structured errors
- Use `400` for bad input logic, `404` for missing resources, `409` for duplicates
- `422` is raised automatically by FastAPI — you never raise it manually
- Custom handlers give you full control over the error response body

---

*Next: `07_crud_app` — putting everything together: path params, query params,
request body, response models, and error handling in one complete CRUD API.*