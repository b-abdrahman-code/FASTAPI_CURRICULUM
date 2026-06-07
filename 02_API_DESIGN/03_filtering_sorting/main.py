from fastapi import FastAPI, Query
from typing import Optional, List

app = FastAPI()

products = [
    {"id": 1, "name": "Laptop", "category": "electronics", "price": 999, "rating": 4.5},
    {"id": 2, "name": "Phone", "category": "electronics", "price": 699, "rating": 4.2},
    {"id": 3, "name": "Desk", "category": "furniture", "price": 350, "rating": 4.0},
    {"id": 4, "name": "Chair", "category": "furniture", "price": 250, "rating": 4.7},
    {"id": 5, "name": "Tablet", "category": "electronics", "price": 499, "rating": 3.9},
]

@app.get("/products")
def list_products(
    q: Optional[str] = None,
    category: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    sort: Optional[str] = Query(None, description="Field to sort by. Prefix with - for descending. e.g. price or -price"),
):
    results = products.copy()

    # Filtering
    if q:
        results = [p for p in results if q.lower() in p["name"].lower()]
    if category:
        results = [p for p in results if p["category"] == category]
    if min_price is not None:
        results = [p for p in results if p["price"] >= min_price]
    if max_price is not None:
        results = [p for p in results if p["price"] <= max_price]

    # Sorting
    if sort:
        reverse = sort.startswith("-")
        field = sort.lstrip("-")
        if field in ("price", "rating", "name"):
            results.sort(key=lambda x: x[field], reverse=reverse)

    return {"count": len(results), "items": results}
