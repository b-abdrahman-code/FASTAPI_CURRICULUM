# REST API Design Principles

Good API design makes your API intuitive, consistent, and easy to use.

## Key Rules
- **Nouns, not verbs** in URLs: `/users` not `/getUsers`
- **Plural resource names**: `/users`, `/orders`, `/products`
- **HTTP methods** express the action:
  - `GET` → read
  - `POST` → create
  - `PUT/PATCH` → update
  - `DELETE` → delete
- **Nested resources** for relationships: `/users/{id}/orders`
- **Consistent naming**: use `snake_case` or `camelCase` — pick one

## Status Codes Matter
Return the right code, not just 200 for everything.
