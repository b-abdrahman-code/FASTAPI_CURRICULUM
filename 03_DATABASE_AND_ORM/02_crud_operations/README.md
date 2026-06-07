# CRUD Operations

CRUD = Create, Read, Update, Delete. The four basic operations for any resource.

## Pattern: Separate CRUD functions from routes
Keep DB logic in a `crud.py` file, route logic in `routers/`.
This makes testing easier and keeps routes clean.

## Pydantic ↔ SQLAlchemy
- **Pydantic**: validates request/response data (schemas)
- **SQLAlchemy**: maps to database rows (models)

They're different — don't mix them up.
