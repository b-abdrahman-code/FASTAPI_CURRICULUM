from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

app = FastAPI(
    title="Response Models",
    description="Learn how to control exactly what your API returns.",
    version="0.5.0",
)


# ── Models ────────────────────────────────────────────────────────────────────

# Input model — what the caller sends in the request body.
# Contains the password because we need it to create the account.
class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    email: str
    password: str = Field(..., min_length=8)


# Base output model — what we are always willing to return.
# No password field here, so it can never leak regardless of what the
# function returns.
class UserOut(BaseModel):
    id: int
    name: str
    email: str


# Detailed output model for authenticated endpoints.
# Inheriting from UserOut means we get id, name, and email for free
# and only need to add the extra fields.
class UserOutDetailed(UserOut):
    created_at: str


# ── In-memory store ───────────────────────────────────────────────────────────
db: dict[int, dict] = {}
next_id = 1


# ── Routes ───────────────────────────────────────────────────────────────────

# response_model=UserOut tells FastAPI:
#   1. Validate the return value against UserOut
#   2. Strip any fields not declared in UserOut (password, in this case)
#   3. Document the response schema in /docs
#
# The function can safely return the full record including the password —
# response_model filters it out before it ever leaves the server.
@app.post("/users", response_model=UserOut, status_code=201)
def create_user(user: UserCreate):
    global next_id
    db[next_id] = {
        "id": next_id,
        "name": user.name,
        "email": user.email,
        "password": user.password,          # stored internally, never returned
        "created_at": datetime.now().isoformat(),
    }
    record = db[next_id]
    next_id += 1
    return record                           # password stripped by response_model


# list[UserOut] works for collections — FastAPI validates and filters every
# item in the list the same way it does for a single object.
@app.get("/users", response_model=list[UserOut])
def list_users():
    return list(db.values())


# UserOutDetailed includes created_at — useful for an admin or profile view.
# The caller gets more information than the basic list endpoint returns.
@app.get("/users/{user_id}", response_model=UserOutDetailed)
def get_user(user_id: int):
    if user_id not in db:
        return {}
    return db[user_id]


# ── response_model_exclude_unset ──────────────────────────────────────────────
# By default FastAPI includes every field in the model, filling in defaults for
# fields the function did not set. With exclude_unset=True only fields that were
# explicitly set in the returned object are included.
# Useful for PATCH-style endpoints where you only want to show changed fields.

class UserPatch(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None


@app.patch("/users/{user_id}", response_model=UserOut, response_model_exclude_unset=True)
def patch_user(user_id: int, patch: UserPatch):
    if user_id not in db:
        return {}
    updates = patch.model_dump(exclude_none=True)
    db[user_id].update(updates)
    return db[user_id]


# ── response_model_exclude & response_model_include ──────────────────────────
# Fine-grained control over which fields appear without defining a new model.
# exclude hides specific fields; include shows only the listed fields.

@app.get("/users/{user_id}/public", response_model=UserOut, response_model_include={"id", "name"})
def get_public_profile(user_id: int):
    """Returns only id and name — email is excluded even though UserOut has it."""
    if user_id not in db:
        return {}
    return db[user_id]