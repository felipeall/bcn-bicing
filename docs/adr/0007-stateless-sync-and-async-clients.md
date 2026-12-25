# Offer stateless sync and async SDK clients

The SDK has a sync client for scripts and an async client for the backend, with the same methods. Neither polls, caches or retries: each call fetches from Bicing and returns. How fresh data must be, and what to do on failure, depends on the caller, so the backend keeps its own cache.

## Consequences

- Both clients must be changed together. Parsing is shared, and the tests run against both.
- Each feed can be fetched separately, so the backend can cache them for different times. This exposes three types that follow Bicing's feeds, which users should treat as opaque.
- Callers who fetch often must add their own cache.
