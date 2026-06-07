# 02 — Path Parameters

A **path parameter** is a variable segment inside a URL, wrapped in curly braces.
FastAPI extracts it, converts it to the declared type, and validates it — all
automatically.

```
GET /products/42
                └─ path parameter: 42
```

## Declaring a path parameter

```python
@app.get("/{item_id}")
def get_item(item_id: int):
    return {"item_id": item_id}
```

The name inside `{}` must match the function argument name exactly.
The type hint (`int`) does three things:

1. **Extracts** the raw string `"42"` from the URL
2. **Converts** it to the Python integer `42`
3. **Rejects** anything that cannot be converted — `/abc` returns a `422 Unprocessable Entity` with a clear error message, no extra code needed

## Multiple parameters

You can have as many path parameters as you need. They are matched by name,
not by position in the function signature.

```python
@app.get("/users/{user_id}/orders/{order_id}")
def get_order(user_id: int, order_id: int):
    return {"user_id": user_id, "order_id": order_id}
```

`GET /users/3/orders/17` → `{"user_id": 3, "order_id": 17}`

## Order matters: fixed routes before dynamic ones

FastAPI evaluates routes in the order they are declared. If a dynamic route
comes first, it will swallow requests meant for a fixed route.

```python
# ✅ Correct — /users/me is declared first
@app.get("/users/me")
def get_current_user(): ...

@app.get("/users/{user_id}")
def get_user(user_id: int): ...
```

```python
# ❌ Wrong — /users/{user_id} matches "me" first and tries to cast it to int
@app.get("/users/{user_id}")
def get_user(user_id: int): ...

@app.get("/users/me")       # never reached
def get_current_user(): ...
```

## Restricting values with Enum

When only a specific set of strings is valid, use an `Enum`. FastAPI rejects
anything outside the defined values and lists the valid choices in the error.

```python
from enum import Enum

class Size(str, Enum):
    small  = "small"
    medium = "medium"
    large  = "large"

@app.get("/pizza/{size}")
def get_pizza(size: Size):
    prices = {Size.small: 8, Size.medium: 12, Size.large: 16}
    return {"size": size, "price": prices[size]}
```

Inherit from **both `str` and `Enum`** so FastAPI serialises the value as a
plain JSON string (`"medium"`) rather than the Python Enum object.

`GET /pizza/huge` → `422` with the message: `value is not a valid enumeration member; permitted: 'small', 'medium', 'large'`

## Using a dictionary as a data store

A plain `dict` keyed by ID is the simplest in-memory data store. It makes
examples realistic without requiring a database.

```python
PRODUCTS: dict[int, dict] = {
    1: {"id": 1, "name": "Keyboard", "category": "electronics", "price": 49.99},
    2: {"id": 2, "name": "T-Shirt",  "category": "clothing",    "price": 19.99},
    3: {"id": 3, "name": "Coffee",   "category": "food",         "price":  8.99},
}

@app.get("/products/{product_id}")
def get_product(product_id: int):
    product = PRODUCTS.get(product_id)  # returns None if key is missing
    if product is None:
        return {"error": f"No product with id {product_id}"}
    return product
```

`dict.get(key)` is safer than `dict[key]` — it returns `None` instead of
raising a `KeyError` when the key does not exist.

You can combine an Enum with a dict lookup to filter by category:

```python
@app.get("/products/category/{category}")
def get_by_category(category: Category):
    matches = [p for p in PRODUCTS.values() if p["category"] == category]
    return {"category": category, "results": matches}
```

## What FastAPI does automatically

| Situation | Behaviour |
|-----------|-----------|
| `/items/42` with `item_id: int` | converts `"42"` → `42` |
| `/items/abc` with `item_id: int` | returns `422` with an error message |
| `/pizza/huge` with `size: Size` | returns `422` listing valid choices |
| `/pizza/medium` with `size: Size` | converts `"medium"` → `Size.medium` |

## Key takeaways

- Wrap variable segments in `{}` and match the name in the function signature.
- Type hints drive automatic conversion and validation — no manual parsing.
- Declare fixed routes **before** dynamic ones to avoid shadowing.
- Use `Enum` to restrict a parameter to a known set of values.
- A plain `dict` is enough for a data store in these early lessons.

---

*Next: `03_query_parameters` — optional filters, default values, and combining
query params with path params.*