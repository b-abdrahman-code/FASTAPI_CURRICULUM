import json
import time
from fastapi import FastAPI
from typing import Optional

# Try to import redis, fall back to a simple dict cache for demo
try:
    import redis
    cache = redis.Redis(host="localhost", port=6379, decode_responses=True)
    cache.ping()
    USING_REDIS = True
except Exception:
    # Fallback: in-memory dict (for running without Redis)
    _mem_cache = {}
    class FakeRedis:
        def get(self, key):
            item = _mem_cache.get(key)
            if item and item["exp"] > time.time():
                return item["val"]
            return None
        def setex(self, key, seconds, value):
            _mem_cache[key] = {"val": value, "exp": time.time() + seconds}
        def delete(self, key):
            _mem_cache.pop(key, None)
    cache = FakeRedis()
    USING_REDIS = False

app = FastAPI()

# Simulate a slow DB call
def slow_db_query(product_id: int) -> dict:
    time.sleep(0.5)  # Pretend this takes 500ms
    return {"id": product_id, "name": f"Product {product_id}", "price": product_id * 10}

@app.get("/products/{pid}")
def get_product(pid: int):
    cache_key = f"product:{pid}"

    # 1. Try cache
    cached = cache.get(cache_key)
    if cached:
        return {"source": "cache", "data": json.loads(cached)}

    # 2. Cache miss → query DB
    data = slow_db_query(pid)

    # 3. Store in cache for 60 seconds
    cache.setex(cache_key, 60, json.dumps(data))

    return {"source": "database", "data": data}

@app.delete("/products/{pid}/cache")
def invalidate_cache(pid: int):
    cache.delete(f"product:{pid}")
    return {"message": f"Cache cleared for product {pid}"}

@app.get("/status")
def status():
    return {"redis": USING_REDIS, "message": "Using Redis" if USING_REDIS else "Using in-memory fallback"}
