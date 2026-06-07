# Centralised in-memory stores.
# In a real project this file would hold your database engine and session factory.
# Keeping stores here means routers import from one place instead of each
# declaring their own module-level dicts.

users_db: dict[int, dict] = {}
items_db: dict[int, dict] = {}
