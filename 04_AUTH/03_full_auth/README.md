# Complete Auth System

Putting it all together: registration, login, protected routes.

## Flow
1. `POST /auth/register` → hash password, store user
2. `POST /auth/login` → verify password, return JWT
3. `GET /me` → extract user from JWT, return profile

## The `get_current_user` dependency
This is the key piece — it extracts and validates the JWT
from the `Authorization: Bearer <token>` header, then returns the user.
Inject it into any route that needs authentication.

## Install
```
pip install fastapi passlib[bcrypt] python-jose[cryptography]
```
