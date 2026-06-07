# Password Hashing

**Never store plain text passwords.** Always hash them.

## How Hashing Works
- One-way: hash → can't get password back
- Salt: random data added before hashing, prevents rainbow table attacks
- bcrypt/Argon2: slow by design, makes brute force expensive

## passlib
The standard Python library for password hashing.

```
pip install passlib[bcrypt]
```
