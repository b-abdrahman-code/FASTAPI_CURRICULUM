# JWT Tokens

JWT (JSON Web Token) is a signed token containing claims (user ID, roles, expiry).

## Structure
`header.payload.signature`
- Header: algorithm used
- Payload: data (user_id, exp, etc.)
- Signature: proves it wasn't tampered with

## Flow
1. User logs in → server creates JWT → sends to client
2. Client stores token, sends it in `Authorization: Bearer <token>` header
3. Server verifies signature → trusts the claims inside

## Install
```
pip install python-jose[cryptography]
```
