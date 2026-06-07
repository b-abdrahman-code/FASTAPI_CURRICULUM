# Caching with Redis

Caching stores expensive results so repeat requests are fast.

## When to Cache
- DB queries that rarely change (product catalog, user profiles)
- External API responses
- Computed results (reports, aggregations)

## Cache-Aside Pattern (most common)
1. Check cache → hit? Return it.
2. Miss? Query DB → store in cache → return.
3. On update/delete → invalidate the cache key.

## Install
```
pip install redis
```
Start Redis: `docker run -p 6379:6379 redis`

## TTL (Time To Live)
Always set an expiry so stale data doesn't live forever.
