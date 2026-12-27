# Use GBFS 3.0 as the only source of station data

## Status

Accepted

## Context

Bicing's live station data is available from three places:

- **GBFS 3.0** is the newest version of the open standard for bike-share data.
- **GBFS 2.3** also offers `altitude` and an explicit `status`, but both are outside the standard and the version is older. The `status` adds nothing to the three booleans in 3.0, which match it.
- **The API behind the Smou app** is undocumented and has no per-station report time, which clients need to judge old data (see [ADR 0001](./0001-report-dont-interpret.md)). It probably shares a system with GBFS, so as a fallback it might fail at the same time.

## Decision

We read station data from GBFS 3.0 only, with no fallback source.

## Consequences

- There is one documented format to support.
- Stations have no altitude, and no way to tell maintenance from other reasons for being out of service.
- If GBFS is down, we can only serve data we already have.
- Clients see our own station model, so changing source should not affect them unless fields change.
