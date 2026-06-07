# 03 — Query Parameters

Query parameters come after the `?` in a URL, separated by `&`:

```
GET /items?skip=20&limit=5
           └─────  └─────
           param 1  param 2
```

They are used to filter, paginate, or adjust what a route returns — without
changing which resource is being accessed.

## How FastAPI recognises query parameters

Any function parameter that is **not** present in the path string is treated as
a query parameter automatically. No decorator or special import needed.

```python
@app.get("/items")
def list_items(skip: int = 0, limit: int = 10):
    return fake_db[skip : skip + limit]
```

`skip` and `limit` are not in `"/items"`, so FastAPI reads them from the query
string. The default values make them optional.

| Request | `skip` | `limit` |
|---------|--------|---------|
| `GET /items` | `0` (default) | `10` (default) |
| `GET /items?skip=20` | `20` | `10` (default) |
| `GET /items?skip=0&limit=5` | `0` | `5` |

## Optional vs required parameters

| Declaration | Behaviour |
|-------------|-----------|
| `param: str = "default"` | optional — has a fallback value |
| `param: Optional[str] = None` | optional — defaults to `None` |
| `param: str` | **required** — omitting it returns a `422` |

```python
# Required — GET /items/category (no ?name=...) → 422
@app.get("/items/category")
def items_by_category(name: str):
    ...

# Optional — GET /search?q=laptop  (category and prices can be omitted)
@app.get("/search")
def search(q: str, category: Optional[str] = None):
    ...
```

## Boolean query parameters

FastAPI accepts several string representations for `bool` parameters:

| URL value | Python value |
|-----------|-------------|
| `true`, `1`, `on`, `yes` | `True` |
| `false`, `0`, `off`, `no` | `False` |

```python
@app.get("/items/cheap")
def cheap_items(under_50: bool = True):
    ...
```

`GET /items/cheap?under_50=false` → uses `False` with no extra parsing needed.

## Adding validation with Query()

`Query()` lets you add constraints beyond the type hint. Import it from `fastapi`.

```python
from fastapi import Query

@app.get("/search")
def search(
    q: str = Query(..., min_length=2, max_length=50),
    limit: int = Query(10, ge=1, le=50),
):
    ...
```

- `...` as the first argument means **required** (same as having no default)
- `min_length` / `max_length` — string length bounds
- `ge` / `le` — numeric bounds (`>=` and `<=`)
- All violations return a `422` with a descriptive message automatically

## Building a search endpoint

Combine multiple optional filters for a flexible search route. Apply each
filter only when the caller actually provides it:

```python
@app.get("/search")
def search(
    q: str = Query(..., min_length=2),
    category: Optional[str] = None,
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    limit: int = Query(10, ge=1, le=50),
):
    results = fake_db
    if q:
        results = [i for i in results if q.lower() in i["name"].lower()]
    if category:
        results = [i for i in results if i["category"] == category.lower()]
    if min_price is not None:
        results = [i for i in results if i["price"] >= min_price]
    if max_price is not None:
        results = [i for i in results if i["price"] <= max_price]
    return {"results": results[:limit]}
```

Example requests:

| URL | What it does |
|-----|-------------|
| `/search?q=item` | all items matching "item" |
| `/search?q=item&category=electronics` | filtered by category too |
| `/search?q=item&min_price=50&max_price=200` | price range applied |
| `/search?q=x` | `422` — `q` must be at least 2 characters |

## Combining path and query parameters

Path parameters identify **which** resource; query parameters control **how**
it is returned. Both work together in the same route with no conflict:

```python
@app.get("/items/{item_id}")
def get_item(item_id: int, verbose: bool = True):
    item = fake_db[item_id - 1]
    if not verbose:
        return {"name": item["name"], "price": item["price"]}
    return item
```

`GET /items/5`              → full item detail  
`GET /items/5?verbose=false` → name and price only

## Key takeaways

- Parameters not in the path are query parameters — no extra decorator needed
- A default value makes a parameter optional; no default makes it required
- `Optional[str] = None` and `str = None` both work; `Optional` is more explicit
- `Query()` adds validation rules (length, numeric bounds) enforced automatically
- Path and query parameters can coexist freely in the same route

---

*Next: `04_request_body` — sending data in the request body with Pydantic models,
and the difference between body, path, and query parameters.*