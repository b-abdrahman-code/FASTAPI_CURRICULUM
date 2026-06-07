# 05 — Response Models

A **response model** tells FastAPI exactly what shape to return from a route.
It does three things at once:

1. **Filters** — strips any fields not declared in the model (passwords, tokens, internal data)
2. **Validates** — ensures the return value actually matches the declared shape
3. **Documents** — shows the response schema in `/docs` automatically

## The problem it solves

Without a response model, whatever the function returns goes straight to the
caller. That means a bug or a careless `return db[user_id]` can accidentally
leak a password or an internal field.

```python
# ❌ Risky — the full record, including password, is returned
@app.post("/users")
def create_user(user: UserCreate):
    db[1] = {"id": 1, "name": user.name, "password": user.password}
    return db[1]   # password goes to the caller
```

```python
# ✅ Safe — response_model strips password before the response leaves the server
@app.post("/users", response_model=UserOut)
def create_user(user: UserCreate):
    db[1] = {"id": 1, "name": user.name, "password": user.password}
    return db[1]   # password is filtered out automatically
```

## Separate input and output models

The standard pattern is one model for what comes **in** and a different model
for what goes **out**:

```python
# Input — includes password because we need it to create the account
class UserCreate(BaseModel):
    name: str
    email: str
    password: str

# Output — no password field, so it can never appear in a response
class UserOut(BaseModel):
    id: int
    name: str
    email: str
```

The function can still work with the full record internally. `response_model`
filters the output at the very end, right before serialisation.

## Declaring response_model

Pass it as a keyword argument on the route decorator:

```python
@app.post("/users", response_model=UserOut, status_code=201)
def create_user(user: UserCreate):
    ...
```

For a list of objects, wrap the model in `list[...]`:

```python
@app.get("/users", response_model=list[UserOut])
def list_users():
    return list(db.values())
```

FastAPI applies `UserOut` filtering to every item in the list.

## Inheriting models for different detail levels

A detailed response model can inherit from the base model so you don't
repeat shared fields:

```python
class UserOut(BaseModel):
    id: int
    name: str
    email: str

class UserOutDetailed(UserOut):   # inherits id, name, email
    created_at: str               # adds one extra field
```

Use the simpler model for list endpoints (less data over the wire) and the
detailed model where more context is needed:

```python
@app.get("/users",            response_model=list[UserOut])
def list_users(): ...

@app.get("/users/{user_id}",  response_model=UserOutDetailed)
def get_user(user_id: int): ...
```

## response_model_exclude_unset

By default FastAPI includes every field in the response model, filling in
default values for anything the function did not explicitly set. With
`response_model_exclude_unset=True`, only fields that were actually set in
the returned object appear in the response.

```python
@app.patch("/users/{user_id}", response_model=UserOut, response_model_exclude_unset=True)
def patch_user(user_id: int, patch: UserPatch):
    db[user_id].update(patch.model_dump(exclude_none=True))
    return db[user_id]
```

Useful for `PATCH` endpoints where you only want to confirm what changed.

## response_model_include and response_model_exclude

Sometimes you want to show a subset of an existing model without defining a
brand-new class. Use these options to list the fields to keep or drop:

```python
# Only id and name — email is excluded even though UserOut declares it
@app.get("/users/{user_id}/public",
         response_model=UserOut,
         response_model_include={"id", "name"})
def get_public_profile(user_id: int): ...
```

| Option | What it does |
|--------|-------------|
| `response_model_include={"a", "b"}` | only these fields appear |
| `response_model_exclude={"c"}` | all fields except these appear |
| `response_model_exclude_unset=True` | only explicitly-set fields appear |

These are handy shortcuts, but if the shape differs significantly, a dedicated
model is clearer.

## What FastAPI does automatically

| Situation | Behaviour |
|-----------|-----------|
| Function returns a field not in `response_model` | field is silently stripped |
| Function returns a field with the wrong type | `500` — response validation error |
| `response_model=list[UserOut]` | every item in the list is filtered |
| `/docs` | response schema is shown under the route |

## What happens end to end

1. `POST /users` arrives with `{"name": "Alice", "email": "a@b.com", "password": "secret123"}`
2. FastAPI validates the body against `UserCreate` — all fields present, password long enough
3. `create_user()` stores the full record including the password
4. The function returns `{"id": 1, "name": "Alice", "email": "a@b.com", "password": "secret123"}`
5. FastAPI runs the return value through `UserOut` — `password` is dropped
6. `{"id": 1, "name": "Alice", "email": "a@b.com"}` is sent back with status `201`

## Key takeaways

- `response_model=` on the decorator filters, validates, and documents the response
- Keep input models and output models separate — they have different jobs
- Inherit output models to add fields for more detailed endpoints
- `response_model_exclude_unset=True` is useful for partial-update responses
- `response_model_include` / `response_model_exclude` are quick alternatives to a new model

---

*Next: `06_http_exceptions` — returning proper error responses with `HTTPException`,
custom status codes, and structured error messages.*