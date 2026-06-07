from pydantic import BaseModel, Field
from typing import Optional


# ── User schemas ──────────────────────────────────────────────────────────────
class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    email: str


class UserOut(BaseModel):
    id: int
    name: str
    email: str


# ── Item schemas ──────────────────────────────────────────────────────────────
class ItemCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., gt=0)


class ItemOut(BaseModel):
    id: int
    name: str
    price: float
