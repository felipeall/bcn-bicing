# Offer stateless sync and async SDK clients

The SDK has a sync client for scripts and an async client for the backend, with the same methods. Neither polls, caches or retries: each call fetches from Bicing and returns. How fresh data must be, and what to do on failure, depends on the caller, so the backend keeps its own cache.

## Consequences

- There are two clients to maintain instead of one.
- Each feed can be fetched separately, so callers such as the backend can cache them for different times.
- Callers who fetch often must add their own cache.
