from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from passlib.context import CryptContext
from jose import jwt, JWTError
from datetime import datetime, timedelta
from typing import Optional

SECRET = "change-me-in-production"
ALGO = "HS256"
EXPIRE_MINUTES = 60

pwd = CryptContext(schemes=["bcrypt"])
oauth2 = OAuth2PasswordBearer(tokenUrl="/auth/login")
app = FastAPI()

users_db = {}  # email → {id, name, email, hashed_password}

class RegisterIn(BaseModel):
    name: str; email: str; password: str

# --- Helpers ---
def make_token(user_id: int) -> str:
    exp = datetime.utcnow() + timedelta(minutes=EXPIRE_MINUTES)
    return jwt.encode({"sub": str(user_id), "exp": exp}, SECRET, ALGO)

def get_current_user(token: str = Depends(oauth2)):
    try:
        payload = jwt.decode(token, SECRET, [ALGO])
        uid = int(payload["sub"])
    except JWTError:
        raise HTTPException(401, "Invalid token")
    user = next((u for u in users_db.values() if u["id"] == uid), None)
    if not user:
        raise HTTPException(401, "User not found")
    return user

# --- Routes ---
@app.post("/auth/register", status_code=201)
def register(data: RegisterIn):
    if data.email in users_db:
        raise HTTPException(409, "Email already registered")
    uid = len(users_db) + 1
    users_db[data.email] = {
        "id": uid, "name": data.name,
        "email": data.email,
        "hashed_password": pwd.hash(data.password),
    }
    return {"message": "Registered", "id": uid}

@app.post("/auth/login")
def login(form: OAuth2PasswordRequestForm = Depends()):
    user = users_db.get(form.username)
    if not user or not pwd.verify(form.password, user["hashed_password"]):
        raise HTTPException(401, "Invalid credentials")
    return {"access_token": make_token(user["id"]), "token_type": "bearer"}

@app.get("/me")
def get_me(user=Depends(get_current_user)):
    return {"id": user["id"], "name": user["name"], "email": user["email"]}

@app.get("/private")
def private(user=Depends(get_current_user)):
    return {"message": f"Secret data for {user['name']}"}
