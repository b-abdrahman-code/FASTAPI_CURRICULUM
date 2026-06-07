from fastapi import FastAPI, Depends
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.orm import sessionmaker, Session, relationship, selectinload
from sqlalchemy.ext.declarative import declarative_base
from typing import List
from pydantic import BaseModel

engine = create_engine("sqlite:///./blog.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# --- Models ---
class Author(Base):
    __tablename__ = "authors"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    posts = relationship("Post", back_populates="author", lazy="select")

class Post(Base):
    __tablename__ = "posts"
    id = Column(Integer, primary_key=True)
    title = Column(String)
    author_id = Column(Integer, ForeignKey("authors.id"))
    author = relationship("Author", back_populates="posts")

Base.metadata.create_all(bind=engine)

# --- Schemas ---
class PostOut(BaseModel):
    id: int; title: str
    class Config: from_attributes = True

class AuthorOut(BaseModel):
    id: int; name: str; posts: List[PostOut] = []
    class Config: from_attributes = True

def get_db():
    db = SessionLocal(); yield db; db.close()

app = FastAPI()

@app.post("/authors")
def create_author(name: str, db: Session = Depends(get_db)):
    a = Author(name=name); db.add(a); db.commit(); db.refresh(a)
    return {"id": a.id, "name": a.name}

@app.post("/authors/{aid}/posts")
def create_post(aid: int, title: str, db: Session = Depends(get_db)):
    p = Post(title=title, author_id=aid); db.add(p); db.commit(); db.refresh(p)
    return {"id": p.id, "title": p.title}

# Using selectinload to avoid N+1 — fetches all authors + their posts in 2 queries
@app.get("/authors", response_model=List[AuthorOut])
def list_authors(db: Session = Depends(get_db)):
    return db.query(Author).options(selectinload(Author.posts)).all()
