# Testing FastAPI

FastAPI apps are easy to test using the built-in `TestClient`.

## Install
```
pip install pytest httpx
```

## TestClient
Wraps your FastAPI app for synchronous testing. No need to run a server.

## What to Test
- Happy path: valid input → correct response
- Error cases: missing fields, wrong types, not found
- Auth: protected routes reject unauthenticated requests
- Business logic: pagination, filtering, etc.

## Run Tests
```
pytest test_main.py -v
```
