# SQLAlchemy Setup with FastAPI

SQLAlchemy is the standard Python ORM. It lets you work with databases using Python classes.

## Install
```
pip install sqlalchemy aiosqlite
```
(Using SQLite here for simplicity — swap for PostgreSQL in production)

## Core Concepts
- **Engine**: connection to the database
- **Session**: unit of work (like a transaction)
- **Model**: Python class that maps to a DB table
- **Dependency injection**: inject a DB session into routes with `Depends`

## For Production (PostgreSQL)
```python
DATABASE_URL = "postgresql+asyncpg://user:pass@localhost/dbname"
```
