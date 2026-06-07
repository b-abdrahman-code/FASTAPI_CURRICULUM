from fastapi import FastAPI
from app.routers import users, items

# main.py has one job: create the app and wire everything together.
# Route logic lives in the routers; schema definitions live in models.py;
# data lives in database.py. main.py touches none of that directly.
app = FastAPI(
    title="Structured API",
    description="A multi-file FastAPI project using APIRouter.",
    version="0.8.0",
)

# include_router() mounts the router onto the app.
# The prefix and tags defined on the router are respected automatically.
# You can also override or extend them here:
#   app.include_router(users.router, prefix="/v1/users")  ← adds a version prefix
app.include_router(users.router)
app.include_router(items.router)


@app.get("/", tags=["General"])
def root():
    return {"message": "API is running", "docs": "/docs"}
