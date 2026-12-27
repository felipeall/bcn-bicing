# Report station data without interpreting it

## Status

Accepted

## Context

The SDK and API serve clients with different needs. An app wants stations that are usable now, while an analytics project wants every station, including broken ones.

Bicing's data also contains oddities. Some stations have not reported for hours, some have counts that disagree, and some show available docks while refusing returns. Whether these matter depends on what the client is doing.

## Decision

We return what Bicing reports, tidied into one station model, and leave judgements to clients. There is no stale flag, no "usable station" and no correction of counts that disagree.

Restating facts is allowed: renaming fields, using a district's official name, grouping vehicle types into mechanical and e-bike, measuring the distance to a station, or selecting stations that Bicing reports as in service.

## Consequences

- One model serves every client, and no information is hidden from them.
- Clients must check `last_reported`, `is_installed`, `is_renting` and `is_returning` themselves.
- Clients may repeat the same logic.
