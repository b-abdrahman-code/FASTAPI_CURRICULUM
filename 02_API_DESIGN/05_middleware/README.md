# Middleware

Middleware runs on every request/response. Good for cross-cutting concerns.

## Common Uses
- Logging every request
- Adding timing info
- CORS headers (allow browser requests)
- Request ID tracking
- Compression

## CORS
When your frontend (e.g. React on port 3000) calls your API (port 8000),
the browser blocks it unless CORS headers are present.

## Order Matters
Middleware runs in the order it's added. First in = outermost = runs first on request, last on response.
