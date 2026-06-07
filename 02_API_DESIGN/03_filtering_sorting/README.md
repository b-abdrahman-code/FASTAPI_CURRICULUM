# Filtering & Sorting

Let clients find exactly what they need without fetching everything.

## Filtering
Use query params that map to field conditions:
- `GET /products?category=electronics&min_price=100`

## Sorting
- `GET /products?sort=price` → ascending
- `GET /products?sort=-price` → descending (minus prefix)
- `GET /products?sort=price,name` → multiple fields

## Searching
- `GET /products?q=laptop` → full-text style search
