# Configuration with Environment Variables

Hard-coding secrets is dangerous. Use environment variables instead.

## pydantic-settings
Reads from env vars and `.env` files automatically.

```
pip install pydantic-settings python-dotenv
```

## .env file (never commit to git!)
```
DATABASE_URL=postgresql://...
SECRET_KEY=supersecret
DEBUG=false
```

## Best Practices
- All config in one `Settings` class
- One singleton settings instance (`get_settings()`)
- Different `.env` files per environment: `.env.dev`, `.env.prod`
- Validate all settings on startup (fail fast)
