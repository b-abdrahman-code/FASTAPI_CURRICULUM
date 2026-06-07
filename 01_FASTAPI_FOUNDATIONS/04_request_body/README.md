# 04 — Request Body with Pydantic

For `POST` and `PUT` requests, data travels in the **request body** as JSON —
not in the URL. FastAPI uses **Pydantic models** to define the expected shape of
that data, validate it, and hand you a clean Python object.

## Why not just read raw JSON?

You could parse `request.json()` yourself, but then you'd have to write all the
validation code by hand. Pydantic gives you:

- Type conversion (string `"25"` → integer `25`)
- Constraint checking (`min_length`, `ge`, `le`, …)
- A clear `422 Unprocessable Entity` response on bad input — automatically
- Interactive docs that show the expected schema in `/docs`

## Defining a model

```python
from pydantic import BaseModel, Field
from typing import Optional

class CreateUser(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    email: str
    age: Optional[int] = Field(None, ge=0, le=120)
    bio: Optional[str] = Field(None, max_length=300)
```

- Inherit from `BaseModel` to mark the class as a Pydantic model
- `Field(...)` means **required** (same `...` as `Query(...)` from lesson 03)
- `Field(None, ...)` means **optional** — defaults to `None`
- `ge` / `le` mean `>=` / `<=`; `gt` / `lt` mean `>` / `<`

## Using the model in a route

FastAPI knows a parameter is a request body when its type is a Pydantic model
(not a path param, not a plain type):

```python
@app.post("/users", status_code=201)
def create_user(user: CreateUser):
    ...
```

FastAPI will:
1. Read the raw JSON from the request body
2. Parse and validate every field against the model
3. Pass a fully typed `CreateUser` object to your function
4. Return a `422` with field-level error messages if anything is wrong

`status_code=201` sends back "Created" instead of the default "200 OK".

## Field validation rules

| Rule | Meaning | Applies to |
|------|---------|-----------|
| `min_length` / `max_length` | string length bounds | `str` |
| `ge` / `le` | `>=` / `<=` | `int`, `float` |
| `gt` / `lt` | `>` / `<` | `int`, `float` |
| `pattern` | regex the value must match | `str` |

## Custom validation with field_validator

When a constraint cannot be expressed with `Field()` alone, use `@field_validator`:

```python
from pydantic import field_validator

class CreateUser(BaseModel):
    email: str

    @field_validator("email")
    @classmethod
    def email_must_contain_at(cls, v: str) -> str:
        if "@" not in v:
            raise ValueError("must contain @")
        return v.lower()   # normalise before storing
```

Raise `ValueError` to reject the value; return the (possibly transformed) value
to accept it.

## Separate models for create vs update

A `PUT` endpoint typically does a **partial update** — the caller only sends
the fields they want to change. Use a separate model where every field is
optional:

```python
class UpdateUser(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=50)
    age:  Optional[int] = Field(None, ge=0, le=120)
    bio:  Optional[str] = Field(None, max_length=300)
```

Then use `model_dump(exclude_none=True)` to skip fields the caller left empty:

```python
@app.put("/users/{user_id}")
def update_user(user_id: int, updates: UpdateUser):
    users[user_id].update(updates.model_dump(exclude_none=True))
    return users[user_id]
```

`model_dump()` converts the Pydantic object back to a plain dict.  
`exclude_none=True` drops every field that was not provided.

## A response model

You can also use a Pydantic model as the return type to make the response
contract explicit:

```python
class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    age: Optional[int]
    bio: Optional[str]

@app.get("/users/{user_id}")
def get_user(user_id: int) -> UserResponse:
    return users[user_id]
```

This does not add validation on the way out (yet), but it documents the exact
shape of the response in `/docs`.

## Combining body, path, and query parameters

All three types can appear in one route. FastAPI tells them apart automatically:

| Where it comes from | How FastAPI detects it |
|---------------------|----------------------|
| `{param}` in path string | path parameter |
| Pydantic model type hint | request body |
| plain type, not in path | query parameter |

```python
@app.post("/users/{user_id}/items")
def add_item_to_user(user_id: int, item: ItemBody, notify: bool = False):
    ...
```

- `user_id` → path parameter (it's in the path string)
- `item` → request body (typed as a Pydantic model)
- `notify` → query parameter (plain type, not in path)

`POST /users/3/items?notify=true` with a JSON body:
```json
{"name": "Keyboard", "price": 49.99}
```

## What happens end to end

1. `POST /users` arrives with `{"name": "Alice", "email": "alice@example.com", "age": 30}`
2. FastAPI parses the JSON and runs Pydantic validation
3. `email` is passed through the validator → lowercased
4. A `CreateUser` object is passed to `create_user()`
5. You call `.model_dump()` to turn it into a dict for storage
6. `{"id": 1, "name": "Alice", ...}` is returned with status `201`

## Key takeaways

- Inherit from `BaseModel` to define the shape and rules of the request body
- `Field(...)` = required; `Field(None, ...)` = optional
- `@field_validator` handles logic that `Field()` constraints cannot express
- Use separate models for create (`all required`) and update (`all optional`)
- `model_dump(exclude_none=True)` applies only the fields actually sent
- Body, path, and query parameters all coexist in one route — FastAPI sorts them out

---

*Next: `05_http_exceptions` — returning proper error responses with `HTTPException`,
status codes, and custom error messages.*