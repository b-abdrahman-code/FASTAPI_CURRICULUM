from fastapi import FastAPI

# FastAPI() creates your application instance.
# title, description, and version are optional but appear in the auto-generated
# docs at /docs, so it is worth filling them in from the start.
app = FastAPI(
    title="My First API",
    description="A beginner FastAPI app — routes, path parameters, and type hints.",
    version="0.1.0",
)


# ── Static routes ─────────────────────────────────────────────────────────────
# @app.get("/") registers this function for GET requests to the root URL.
# Return a plain dict — FastAPI serialises it to JSON automatically.
@app.get("/")
def root():
    return {"message": "Hello, FastAPI!"}


# A second static route to show you can have as many as you want.
@app.get("/about")
def about():
    return {
        "app": "My First API",
        "version": "0.1.0",
        "description": "Learning FastAPI step by step.",
    }


# ── Path parameters ───────────────────────────────────────────────────────────
# Wrap a URL segment in {} to make it dynamic.
# The name inside {} must match the function argument name exactly.
@app.get("/hello/{name}")
def greet(name: str):
    return {"message": f"Hello, {name}!"}


# The type hint int does three things:
#   1. Extracts the raw string "3" from the URL
#   2. Converts it to the Python integer 3
#   3. Returns a 422 error automatically if the value is not a valid integer
@app.get("/double/{number}")
def double(number: int):
    return {"number": number, "result": number * 2}


# Multiple path parameters work the same way — one per {} segment.
@app.get("/add/{a}/{b}")
def add(a: int, b: int):
    return {"a": a, "b": b, "result": a + b}