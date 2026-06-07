# API Versioning

Versioning lets you evolve your API without breaking existing clients.

## Common Strategies

### URL Versioning (most common, simplest)
`/v1/users`, `/v2/users`

### Header Versioning
`Accept: application/vnd.api+json;version=2`

## Best Practices
- Default to URL versioning (easy to see, test, bookmark)
- Keep v1 running while clients migrate to v2
- Document what changed between versions
- Deprecate old versions with a warning header
