# Pagination

Never return all records at once. Always paginate large collections.

## Two Main Patterns

### Offset/Limit (simple)
- `GET /items?skip=20&limit=10`
- Easy to implement, works for most cases
- Problem: slow on huge tables, inconsistent if data changes

### Cursor-Based (scalable)
- `GET /items?cursor=abc123&limit=10`
- Response includes `next_cursor` for the next page
- Works well for feeds, infinite scroll
- Consistent even when data changes

## Response Envelope
Always wrap lists with metadata:
```json
{"items": [...], "total": 100, "skip": 0, "limit": 10}
```
