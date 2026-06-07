from fastapi import FastAPI, APIRouter

app = FastAPI(title="Versioned API")

# --- v1 ---
v1 = APIRouter(prefix="/v1", tags=["v1"])

@v1.get("/users/{uid}")
def get_user_v1(uid: int):
    # Old format: flat structure
    return {"id": uid, "name": "Alice", "email": "alice@example.com"}

@v1.get("/users")
def list_users_v1():
    return [{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}]

# --- v2 (improved response structure) ---
v2 = APIRouter(prefix="/v2", tags=["v2"])

@v2.get("/users/{uid}")
def get_user_v2(uid: int):
    # New format: nested with links (HATEOAS-lite)
    return {
        "data": {
            "id": uid,
            "attributes": {"name": "Alice", "email": "alice@example.com"},
        },
        "links": {
            "self": f"/v2/users/{uid}",
            "orders": f"/v2/users/{uid}/orders",
        },
    }

@v2.get("/users")
def list_users_v2(page: int = 1, per_page: int = 10):
    # v2 uses page/per_page instead of skip/limit
    users = [{"id": i, "name": f"User {i}"} for i in range(1, 21)]
    start = (page - 1) * per_page
    return {
        "data": users[start : start + per_page],
        "meta": {"page": page, "per_page": per_page, "total": 20},
    }

app.include_router(v1)
app.include_router(v2)
