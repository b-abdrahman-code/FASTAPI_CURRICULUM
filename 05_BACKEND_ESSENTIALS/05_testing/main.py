# This file contains both the app and tests in one file.
# In a real project, put tests in a separate tests/ folder.

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from pydantic import BaseModel
from typing import Optional

# --- App ---
app = FastAPI()
items = {}

class ItemIn(BaseModel):
    name: str
    price: float

@app.post("/items", status_code=201)
def create(item: ItemIn):
    iid = len(items) + 1
    items[iid] = {"id": iid, **item.model_dump()}
    return items[iid]

@app.get("/items/{iid}")
def get(iid: int):
    if iid not in items:
        raise HTTPException(404, "Not found")
    return items[iid]

@app.delete("/items/{iid}", status_code=204)
def delete(iid: int):
    if iid not in items:
        raise HTTPException(404, "Not found")
    del items[iid]

# --- Tests ---
client = TestClient(app)

def test_create_item():
    r = client.post("/items", json={"name": "Laptop", "price": 999.99})
    assert r.status_code == 201
    data = r.json()
    assert data["name"] == "Laptop"
    assert data["price"] == 999.99
    assert "id" in data

def test_get_item():
    create = client.post("/items", json={"name": "Phone", "price": 699})
    iid = create.json()["id"]
    r = client.get(f"/items/{iid}")
    assert r.status_code == 200
    assert r.json()["name"] == "Phone"

def test_get_missing_item():
    r = client.get("/items/9999")
    assert r.status_code == 404
    assert r.json()["detail"] == "Not found"

def test_create_invalid_item():
    r = client.post("/items", json={"name": "Bad"})  # missing price
    assert r.status_code == 422  # Validation error

if __name__ == "__main__":
    # Quick manual run
    test_create_item(); print("✓ create")
    test_get_item();    print("✓ get")
    test_get_missing_item(); print("✓ 404")
    test_create_invalid_item(); print("✓ validation")
    print("All tests passed!")
