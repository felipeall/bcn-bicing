# Offer stateless sync and async SDK clients

## Status

Accepted

## Context

Analytics scripts are simplest with ordinary blocking calls, while the backend needs async calls to serve many requests at once.

How fresh the data must be, and what to do when Bicing fails, also differs. A script may want to stop, while the backend serves older data.

## Decision

We will offer a sync client and an async client with the same methods. Neither polls, caches or retries: each call fetches from Bicing and returns, or raises an error. Each feed can also be fetched separately.

## Consequences

- Behaviour is predictable, with nothing happening in the background.
- Callers such as the backend can cache each feed for a different time.
- Callers who fetch often must add their own cache.
- There are two clients to maintain instead of one.
