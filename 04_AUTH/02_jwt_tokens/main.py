from datetime import datetime, timedelta
from jose import jwt, JWTError
from fastapi import FastAPI, HTTPException

SECRET_KEY = "your-secret-key-change-this-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_token(data: dict, expires_in_minutes: int = ACCESS_TOKEN_EXPIRE_MINUTES) -> str:
    payload = data.copy()
    payload["exp"] = datetime.utcnow() + timedelta(minutes=expires_in_minutes)
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {e}")

app = FastAPI()

@app.post("/token/create")
def create(user_id: int, role: str = "user"):
    token = create_token({"sub": str(user_id), "role": role})
    return {"access_token": token, "token_type": "bearer"}

@app.get("/token/verify")
def verify(token: str):
    payload = decode_token(token)
    return {"valid": True, "payload": payload}

# Try it:
# 1. POST /token/create?user_id=1&role=admin
# 2. Copy the token
# 3. GET /token/verify?token=<token>
