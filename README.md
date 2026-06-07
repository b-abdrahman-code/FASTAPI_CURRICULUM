# FASTAPI_CURRICULUM

A practical FastAPI learning path for building modern Python APIs from first app to authentication, databases, caching, background tasks, uploads, configuration, and testing.

Each lesson is organized as a small runnable example with:

- `README.md` for the concepts and walkthrough
- `main.py` for the FastAPI code you can run and modify

## What You Will Learn

- FastAPI fundamentals: routes, path parameters, query parameters, request bodies, response models, error handling, dependencies, and routers
- API design patterns: REST principles, pagination, filtering, sorting, versioning, and middleware
- Database work with SQLAlchemy: setup, CRUD operations, and relationships
- Authentication: password hashing, JWT tokens, login flows, and protected routes
- Backend essentials: Redis caching, background tasks, file uploads, configuration, and testing

## Project Structure

```text
FASTAPI_CURRICULUM/
├── 01_FASTAPI_FOUNDATIONS/
│   ├── 01_first_app/
│   ├── 02_path_parameters/
│   ├── 03_query_parameters/
│   ├── 04_request_body/
│   ├── 05_response_models/
│   ├── 06_error_handling/
│   ├── 07_dependency_injection/
│   └── 08_routers/
├── 02_API_DESIGN/
│   ├── 01_rest_principles/
│   ├── 02_pagination/
│   ├── 03_filtering_sorting/
│   ├── 04_versioning/
│   └── 05_middleware/
├── 03_DATABASE_AND_ORM/
│   ├── 01_sqlalchemy_setup/
│   ├── 02_crud_operations/
│   └── 03_relationships/
├── 04_AUTH/
│   ├── 01_password_hashing/
│   ├── 02_jwt_tokens/
│   └── 03_full_auth/
├── 05_BACKEND_ESSENTIALS/
│   ├── 01_caching_with_redis/
│   ├── 02_background_tasks/
│   ├── 03_file_uploads/
│   ├── 04_configuration/
│   └── 05_testing/
└── projects/
```

## Quick Start

Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows PowerShell:

```bash
.\.venv\Scripts\Activate.ps1
```

Install the common dependencies used across the curriculum:

```bash
pip install fastapi uvicorn sqlalchemy passlib[bcrypt] python-jose[cryptography] pydantic-settings redis pytest httpx
```

Run any lesson:

```bash
cd 01_FASTAPI_FOUNDATIONS/01_first_app
uvicorn main:app --reload
```

Then open:

- Swagger UI: <http://127.0.0.1:8000/docs>
- ReDoc: <http://127.0.0.1:8000/redoc>

## Running Tests

Some lessons include test-focused examples. Install the dependencies above, then run:

```bash
pytest
```

## Suggested Learning Order

1. Start with `01_FASTAPI_FOUNDATIONS` to understand the core FastAPI workflow.
2. Move to `02_API_DESIGN` to learn how to design APIs that are easier to use and maintain.
3. Continue with `03_DATABASE_AND_ORM` to connect APIs to persistent data.
4. Study `04_AUTH` to add secure user authentication.
5. Finish with `05_BACKEND_ESSENTIALS` for production-style backend features.

## Notes

- Each folder is intentionally small so you can focus on one concept at a time.
- Run lessons from inside their own folder unless a lesson README says otherwise.
- Use `/docs` often while learning. FastAPI's generated documentation is one of the best ways to inspect and test endpoints quickly.
