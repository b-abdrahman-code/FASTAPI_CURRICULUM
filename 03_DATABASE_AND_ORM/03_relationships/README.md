# Database Relationships

Real apps have related data. SQLAlchemy handles this with relationship().

## Types
- **One-to-Many**: One user has many posts
- **Many-to-Many**: Posts have many tags, tags have many posts

## Loading Strategies
- **Lazy** (default): related data loaded only when accessed — can cause N+1 queries
- **Eager** (`joinedload`/`selectinload`): loads related data upfront in fewer queries

## N+1 Problem
Getting 100 users then loading each user's orders = 101 queries. Bad!
Use `joinedload` or `selectinload` to do it in 1-2 queries.
