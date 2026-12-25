# Use GBFS 3.0 as the only data source

Bicing's data is available through GBFS 2.3, GBFS 3.0 and the undocumented API behind the Smou app. We read GBFS 3.0 only: it is the newest documented standard, and its three booleans matched 2.3's explicit `status` at all 548 stations when we checked.

## Considered options

- **GBFS 2.3:** also offers `altitude` and `status`, but both are outside the GBFS standard and the version is older.
- **Smou's API as a fallback:** it has no per-station report time, which clients need to judge old data (see [ADR 0001](./0001-report-dont-interpret.md)). It probably shares a system with GBFS, so it might fail at the same time.

## Consequences

- Stations have no altitude, and no way to tell maintenance from other reasons for being out of service.
- If GBFS is down, we can only serve data we already have.
- GBFS details stay in one SDK module, so changing source later should not affect consumers unless fields change.
