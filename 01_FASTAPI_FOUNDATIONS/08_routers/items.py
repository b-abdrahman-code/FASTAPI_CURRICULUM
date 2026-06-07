from fastapi import APIRouter, HTTPException
from app.models import ItemCreate, ItemOut
from app.database import items_db

router = APIRouter(prefix="/items", tags=["Items"])

next_item_id = 1


@router.get("/", response_model=list[ItemOut])
def list_items():
    return list(items_db.values())


@router.post("/", response_model=ItemOut, status_code=201)
def create_item(item: ItemCreate):
    global next_item_id
    record = {"id": next_item_id, "name": item.name, "price": item.price}
    items_db[next_item_id] = record
    next_item_id += 1
    return record


@router.get("/{item_id}", response_model=ItemOut)
def get_item(item_id: int):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    return items_db[item_id]


@router.put("/{item_id}", response_model=ItemOut)
def update_item(item_id: int, item: ItemCreate):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    items_db[item_id].update({"name": item.name, "price": item.price})
    return items_db[item_id]


@router.delete("/{item_id}", status_code=204)
def delete_item(item_id: int):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail=f"Item {item_id} not found")
    del items_db[item_id]
