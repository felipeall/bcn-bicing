# Provide live station data only

This repository provides Bicing's current station data and nothing else. Analytics projects are expected to use it, but their work belongs in their own repositories, so there is no storage, history or analysis here.

## Considered options

- **History:** Open Data BCN already publishes monthly archives with 5-minute snapshots. They lack disabled counts and arrive after each month ends.
- **Forecasts:** Bicing's app has an undocumented prediction API of unknown accuracy.
- **Stations missing from the main feed:** finding them takes about 550 requests per scan, and many results are workshops, merged stations or past events.

## Consequences

- The backend needs no database.
- Anything not captured in the archives, such as past disabled counts, cannot be recovered later.
