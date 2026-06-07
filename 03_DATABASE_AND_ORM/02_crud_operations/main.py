from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel
from typing import Optional, List

# DB setup
engine = create_engine("sqlite:///./shop.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# Model
class ProductModel(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    stock = Column(Integer, default=0)

Base.metadata.create_all(bind=engine)

# Schemas
class ProductCreate(BaseModel):
    name: str
    price: float
    stock: int = 0

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    price: Optional[float] = None
    stock: Optional[int] = None

class ProductOut(BaseModel):
    id: int
    name: str
    price: float
    stock: int
    class Config:
        from_attributes = True

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

app = FastAPI()

@app.post("/products", response_model=ProductOut, status_code=201)
def create(data: ProductCreate, db: Session = Depends(get_db)):
    p = ProductModel(**data.model_dump())
    db.add(p); db.commit(); db.refresh(p)
    return p

@app.get("/products", response_model=List[ProductOut])
def read_all(db: Session = Depends(get_db)):
    return db.query(ProductModel).all()

@app.get("/products/{pid}", response_model=ProductOut)
def read_one(pid: int, db: Session = Depends(get_db)):
    p = db.get(ProductModel, pid)
    if not p: raise HTTPException(404, "Not found")
    return p

@app.patch("/products/{pid}", response_model=ProductOut)
def update(pid: int, data: ProductUpdate, db: Session = Depends(get_db)):
    p = db.get(ProductModel, pid)
    if not p: raise HTTPException(404, "Not found")
    for k, v in data.model_dump(exclude_none=True).items():
        setattr(p, k, v)
    db.commit(); db.refresh(p)
    return p

@app.delete("/products/{pid}", status_code=204)
def delete(pid: int, db: Session = Depends(get_db)):
    p = db.get(ProductModel, pid)
    if not p: raise HTTPException(404, "Not found")
    db.delete(p); db.commit()
