from fastapi import APIRouter, HTTPException
from app.models import UserCreate, UserOut
from app.database import users_db

# prefix="/users" means every route below is relative to /users.
# Writing @router.get("/") here becomes GET /users/ in the final app.
# tags=["Users"] groups all these routes under a "Users" section in /docs.
router = APIRouter(prefix="/users", tags=["Users"])

next_user_id = 1


@router.get("/", response_model=list[UserOut])
def list_users():
    return list(users_db.values())


@router.post("/", response_model=UserOut, status_code=201)
def create_user(user: UserCreate):
    global next_user_id
    record = {"id": next_user_id, "name": user.name, "email": user.email}
    users_db[next_user_id] = record
    next_user_id += 1
    return record


@router.get("/{user_id}", response_model=UserOut)
def get_user(user_id: int):
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    return users_db[user_id]


@router.delete("/{user_id}", status_code=204)
def delete_user(user_id: int):
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    del users_db[user_id]
