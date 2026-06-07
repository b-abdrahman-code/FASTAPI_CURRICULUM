from fastapi import FastAPI
from pydantic import BaseModel, Field, field_validator
from typing import Optional

app = FastAPI(
    title="Request Body",
    description="Learn how to send and validate data in the request body using Pydantic.",
    version="0.4.0",
)


# ── Pydantic models ───────────────────────────────────────────────────────────
# A Pydantic model defines the expected shape of the incoming JSON.
# FastAPI reads the request body, parses the JSON, validates every field,
# and hands you a clean Python object — all automatically.

class CreateUser(BaseModel):
    # Field() adds validation rules on top of the type hint.
    # ... as the first argument means the field is required.
    name: str = Field(..., min_length=2, max_length=50, description="Full name")
    email: str = Field(..., description="Email address")
    age: Optional[int] = Field(None, ge=0, le=120, description="Age in years")
    bio: Optional[str] = Field(None, max_length=300, description="Short bio")

    # field_validator lets you add custom logic beyond simple constraints.
    # Here we normalise the email to lowercase so storage is consistent.
    @field_validator("email")
    @classmethod
    def email_must_contain_at(cls, v: str) -> str:
        if "@" not in v:
            raise ValueError("must contain @")
        return v.lower()


# A separate model for updates so every field is optional.
# This way the caller only sends what they want to change.
class UpdateUser(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=50)
    age: Optional[int] = Field(None, ge=0, le=120)
    bio: Optional[str] = Field(None, max_length=300)


# A model just for responses — keeps the API contract explicit and makes it
# easy to add or remove fields from the response without touching storage.
class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    age: Optional[int]
    bio: Optional[str]


# ── In-memory store ───────────────────────────────────────────────────────────
users: dict[int, dict] = {}
next_id = 1


# ── Create ────────────────────────────────────────────────────────────────────
# FastAPI sees that `user` is typed as a Pydantic model (not a path or query
# param), so it reads the JSON body and validates it automatically.
# status_code=201 means "Created" — more accurate than the default 200 "OK".
@app.post("/users", status_code=201)
def create_user(user: CreateUser) -> UserResponse:
    global next_id
    record = {"id": next_id, **user.model_dump()}
    users[next_id] = record
    next_id += 1
    return record


# ── Read one ──────────────────────────────────────────────────────────────────
@app.get("/users/{user_id}")
def get_user(user_id: int) -> UserResponse:
    if user_id not in users:
        return {"error": f"No user with id {user_id}"}
    return users[user_id]


# ── Read all ──────────────────────────────────────────────────────────────────
@app.get("/users")
def list_users():
    return {"total": len(users), "users": list(users.values())}


# ── Update (partial) ──────────────────────────────────────────────────────────
# model_dump(exclude_none=True) skips every field the caller left as None,
# so we only overwrite fields that were actually sent in the request.
@app.put("/users/{user_id}")
def update_user(user_id: int, updates: UpdateUser):
    if user_id not in users:
        return {"error": f"No user with id {user_id}"}
    users[user_id].update(updates.model_dump(exclude_none=True))
    return users[user_id]


# ── Delete ────────────────────────────────────────────────────────────────────
@app.delete("/users/{user_id}", status_code=204)
def delete_user(user_id: int):
    if user_id not in users:
        return {"error": f"No user with id {user_id}"}
    del users[user_id]


# ── Combining body + path + query ─────────────────────────────────────────────
# All three parameter types can appear in one route.
# FastAPI tells them apart by where the param is declared:
#   - in the path string  → path parameter
#   - Pydantic model type → request body
#   - everything else     → query parameter
class ItemBody(BaseModel):
    name: str = Field(..., min_length=1)
    price: float = Field(..., gt=0)

@app.post("/users/{user_id}/items")
def add_item_to_user(user_id: int, item: ItemBody, notify: bool = False):
    if user_id not in users:
        return {"error": f"No user with id {user_id}"}
    return {
        "user_id": user_id,
        "item": item.model_dump(),
        "notification_sent": notify,
    }