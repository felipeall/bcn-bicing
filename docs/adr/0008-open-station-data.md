# Keep station data open to everyone

## Status

Accepted

## Context

Bicing's station data is already public, and an API key inside an app could be extracted. Because responses are cached, callers have little influence on how often we call Bicing.

Every filter or search adds options to maintain and creates variants of each response, which share caches poorly. The full station list is small, so clients can filter and sort it themselves.

## Decision

The station routes are public and read-only. They need no key, and any website may call them. They return the full station list, one station, or the stations nearest to a location ([ADR 0011](./0011-offer-the-nearest-stations.md)). Other filtering is left to clients.

## Consequences

- Clients can start using station data without signing up.
- The same request gets the same response for everyone, so cached copies can be shared.
- Clients do most filtering and sorting themselves.
- We cannot identify or block a single caller. If abuse appears, we will need rate limiting.
