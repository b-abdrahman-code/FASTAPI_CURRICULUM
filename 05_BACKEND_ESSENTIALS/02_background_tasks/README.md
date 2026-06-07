# Background Tasks

Some work shouldn't block the HTTP response: sending emails, processing files, logging, etc.

## FastAPI BackgroundTasks
Built-in, simple, runs after response is sent.
Good for: lightweight tasks (sending a notification email, logging an event).
Not good for: heavy work, retries, distributed workers.

## When to Use Celery Instead
- Task takes > a few seconds
- You need retry logic
- You need to run tasks on a schedule
- You need to distribute work across machines

## Install (for Celery)
```
pip install celery redis
```
