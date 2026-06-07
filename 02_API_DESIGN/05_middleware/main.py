import time
import uuid
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

# CORS — allow requests from your frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://yourfrontend.com"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom middleware: request logging + timing
@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = str(uuid.uuid4())[:8]
    start = time.perf_counter()

    logger.info(f"[{request_id}] → {request.method} {request.url.path}")

    response = await call_next(request)

    duration_ms = (time.perf_counter() - start) * 1000
    logger.info(f"[{request_id}] ← {response.status_code} ({duration_ms:.1f}ms)")

    # Add headers so clients can see the request ID and timing
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Response-Time"] = f"{duration_ms:.1f}ms"

    return response

@app.get("/")
def root():
    return {"message": "Check your terminal for request logs"}

@app.get("/slow")
async def slow_endpoint():
    import asyncio
    await asyncio.sleep(0.5)
    return {"message": "That was slow"}
