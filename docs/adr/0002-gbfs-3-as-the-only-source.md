# Use GBFS 3.0 as the only data source

## Status

Superseded by [ADR 0014](./0014-offer-every-provider.md) for the SDK, which now offers every provider. It still holds for our own station model and the HTTP API. [ADR 0012](./0012-cover-smou-accounts-in-the-sdk.md) covers accounts. One reason below no longer holds: SMOU's map layer does have a report time for each station. GBFS stays the default, because it is a documented standard.

## Context

Bicing's live data is available from three places:

- **GBFS 3.0** is the newest version of the open standard for bike-share data.
- **GBFS 2.3** also offers `altitude` and an explicit `status`, but both are outside the standard and the version is older.
- **The API behind the Smou app** is undocumented and has no per-station report time, which clients need to judge old data (see [ADR 0001](./0001-report-dont-interpret.md)). It probably shares a system with GBFS, so as a fallback it might fail at the same time.

When we compared the two GBFS versions, the three booleans in 3.0 matched the `status` in 2.3 at all 548 stations.

## Decision

We will read GBFS 3.0 only, with no fallback source.

## Consequences

- There is one documented format to support.
- Stations have no altitude, and no way to tell maintenance from other reasons for being out of service.
- If GBFS is down, we can only serve data we already have.
- Consumers see our own station model, so changing source later should not affect them unless fields change.
