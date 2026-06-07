# 01 — Your First FastAPI App

FastAPI is a modern Python web framework for building APIs. It is fast to run
(built on Starlette and Pydantic) and fast to write — a working API needs only
a few lines of code.

## Installation

```
pip install fastapi uvicorn
```

`fastapi` is the framework. `uvicorn` is the ASGI server that runs it.

## Running the app

```
uvicorn main:app --reload
```

| Part | Meaning |
|------|---------|
| `main` | the filename (`main.py`) |
| `app` | the `FastAPI()` instance inside that file |
| `--reload` | restarts the server on every file save — use in development only |

Once it starts you will see:

```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
```

## Creating the app instance

```python
app = FastAPI(
    title="My First API",
    description="A beginner FastAPI app.",
    version="0.1.0",
)
```

`FastAPI()` creates your application. The keyword arguments are optional but
they populate the auto-generated docs, so it is worth filling them in.

## Defining routes

A **route** connects a URL path and an HTTP method to a Python function.

```python
@app.get("/")
def root():
    return {"message": "Hello, FastAPI!"}
```

- `@app.get("/")` is the **route decorator** — it registers the function for
  `GET` requests to `/`
- The function returns a plain Python dict
- FastAPI serialises that dict to JSON automatically and sends it with `200 OK`

You can have as many routes as you need:

```python
@app.get("/about")
def about():
    return {"app": "My First API", "version": "0.1.0"}
```

`GET /about` → `{"app": "My First API", "version": "0.1.0"}`

## Path parameters

Wrap a URL segment in `{}` to make it dynamic. The name inside `{}` must match
the function argument name exactly.

```python
@app.get("/hello/{name}")
def greet(name: str):
    return {"message": f"Hello, {name}!"}
```

`GET /hello/Alice` → `{"message": "Hello, Alice!"}`  
`GET /hello/Bob`   → `{"message": "Hello, Bob!"}`

The **type hint** (`str`) is not just documentation — FastAPI uses it to
validate the incoming value. Declare `int` and FastAPI will reject anything that
cannot be converted to an integer:

```python
@app.get("/double/{number}")
def double(number: int):
    return {"number": number, "result": number * 2}
```

| Request | Response |
|---------|----------|
| `GET /double/4` | `{"number": 4, "result": 8}` |
| `GET /double/abc` | `422 Unprocessable Entity` — clear error, no crash |

You can also have more than one path parameter in a single route:

```python
@app.get("/add/{a}/{b}")
def add(a: int, b: int):
    return {"a": a, "b": b, "result": a + b}
```

`GET /add/3/4` → `{"a": 3, "b": 4, "result": 7}`

## Interactive documentation

FastAPI generates two documentation UIs automatically — no configuration needed:

| URL | UI |
|-----|----|
| `/docs` | Swagger UI — try every endpoint directly in the browser |
| `/redoc` | ReDoc — clean, readable reference |

Both update the moment you add or change a route.

## What happens end to end

1. You run `uvicorn main:app --reload`
2. A request arrives: `GET /hello/Alice`
3. FastAPI matches the path to `greet`, extracts `name="Alice"`, validates the type
4. Your function runs and returns a dict
5. FastAPI serialises the dict to JSON and sends back `200 OK`

## Key takeaways

- `FastAPI()` creates the app; `uvicorn main:app --reload` runs it
- `@app.get(...)` registers a function as a route handler
- Return a plain dict — FastAPI handles the JSON conversion
- Type hints on path parameters give you automatic conversion and validation
- `/docs` is always available — use it while you develop

---

*Next: `02_path_parameters` — ordering rules, Enum to restrict allowed values,
and using a dict as a simple in-memory data store.*