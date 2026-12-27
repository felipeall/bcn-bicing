# Keep the API open, small and identical for everyone

## Status

Accepted. The part about searching by distance is superseded by [ADR 0011](./0011-offer-the-nearest-stations.md). Account routes are an exception, added by [ADR 0012](./0012-add-account-routes.md).

## Context

The data is already public, and an API key inside an app could be extracted. Because responses are cached, callers have little influence on how often we call Bicing.

Filters or a "nearby" search would add options to maintain and create many variants of each response. The full station list is only about 33 KB compressed, so clients can filter and sort it themselves.

## Decision

We will offer a public, read-only API without keys, which any website may call. It returns the full station list, one station, or a health check, with no filters.

## Consequences

- Clients can start using the API without signing up.
- Every caller gets the same response, so cached copies can be shared.
- Clients do their own filtering and distance sorting.
- We cannot identify or block a single caller. If abuse appears, we will need rate limiting.
