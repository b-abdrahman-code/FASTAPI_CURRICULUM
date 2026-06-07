from passlib.context import CryptContext
from fastapi import FastAPI
from pydantic import BaseModel

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

# Demo
app = FastAPI()

class PasswordTest(BaseModel):
    password: str

@app.post("/hash")
def hash_pw(data: PasswordTest):
    hashed = hash_password(data.password)
    return {
        "original": data.password,
        "hashed": hashed,
        "note": "Different every time due to salt!",
    }

@app.post("/verify")
def verify_pw(plain: str, hashed: str):
    ok = verify_password(plain, hashed)
    return {"match": ok}

# Quick test (run directly)
if __name__ == "__main__":
    h = hash_password("mypassword123")
    print("Hashed:", h)
    print("Verify correct:", verify_password("mypassword123", h))
    print("Verify wrong:  ", verify_password("wrongpassword", h))
