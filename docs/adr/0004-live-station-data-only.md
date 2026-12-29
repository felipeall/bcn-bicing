# Provide live station data only

## Status

Accepted for the API, and for history. For the SDK, the limit to station data is superseded by [ADR 0012](./0012-cover-smou-accounts-in-the-sdk.md), and the part about forecasts by [ADR 0013](./0013-offer-smou-predictions.md).

## Context

Both an app and analytics projects will use this work, which raises the question of how much belongs here. We considered three additions:

- **History:** Open Data BCN already publishes monthly archives with 5-minute snapshots. They lack disabled counts and arrive after each month ends.
- **Forecasts:** Bicing's app has an undocumented prediction API of unknown accuracy.
- **Stations missing from the main feed:** finding them takes about 550 requests per scan, and many results are workshops, merged stations or past events.

## Decision

We will provide Bicing's current station data and nothing else. History, analysis and forecasts belong in the projects that need them.

## Consequences

- The scope stays small, and the backend needs no database.
- Analytics projects must collect or import history themselves.
- Anything the public archives leave out, such as past disabled counts, cannot be recovered later.
