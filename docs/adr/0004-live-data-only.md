# Provide live data only

## Status

Accepted

## Context

Both an app and analytics projects use this work, which raises the question of how much belongs here. Three additions are possible:

- **History:** Open Data BCN already publishes monthly archives with 5-minute snapshots. They lack disabled counts and arrive after each month ends.
- **Forecasts:** Bicing's app has an undocumented prediction API of unknown accuracy.
- **Stations missing from the main feed:** finding them takes hundreds of requests per scan, and many results are workshops, merged stations or past events.

## Decision

We provide what Bicing reports now. History, analysis, forecasts and unlisted stations belong in the projects that need them.

## Consequences

- The scope stays small, and the API needs no database.
- Analytics projects must collect or import history themselves.
- Anything the public archives leave out, such as past disabled counts, cannot be recovered later.
