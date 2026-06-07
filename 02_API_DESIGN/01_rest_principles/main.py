from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(title="REST Design Example")

class Order(BaseModel):
    product: str
    quantity: int

class OrderOut(Order):
    id: int
    user_id: int
    status: str = "pending"

users = {1: "Alice", 2: "Bob"}
orders = {}
order_counter = 1

# GET    /users          → list all users
@app.get("/users")
def list_users():
    return [{"id": k, "name": v} for k, v in users.items()]

# GET    /users/{id}     → get one user
@app.get("/users/{user_id}")
def get_user(user_id: int):
    if user_id not in users:
        raise HTTPException(404, "User not found")
    return {"id": user_id, "name": users[user_id]}

# POST   /users/{id}/orders  → create order for user
@app.post("/users/{user_id}/orders", status_code=201)
def create_order(user_id: int, order: Order):
    global order_counter
    if user_id not in users:
        raise HTTPException(404, "User not found")
    o = OrderOut(id=order_counter, user_id=user_id, **order.model_dump())
    orders[order_counter] = o
    order_counter += 1
    return o

# GET    /users/{id}/orders  → list user's orders
@app.get("/users/{user_id}/orders", response_model=List[OrderOut])
def list_user_orders(user_id: int):
    return [o for o in orders.values() if o.user_id == user_id]
