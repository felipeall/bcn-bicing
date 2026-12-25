# Report station data without interpreting it

## Status

Accepted. The part about a `nearby` route is superseded by [ADR 0011](./0011-offer-the-nearest-stations.md).

## Context

The SDK and backend serve consumers with different needs. An app wants stations that are usable now, while an analytics project wants every station, including broken ones.

Bicing's data also contains oddities. Some stations have not reported for hours, some have counts that disagree, and some show available docks while refusing returns. Whether these matter depends on what the consumer is doing.

## Decision

We will return what Bicing reports, tidied into one station model, and leave judgements to clients. There is no stale flag, no "usable station", no correction of counts that disagree, and no `nearby` route.

Restating the data is allowed: renaming fields, parsing the district and using its official name, and grouping vehicle types into mechanical and e-bike.

## Consequences

- One model serves every consumer, and no information is hidden from them.
- Clients must check `last_reported`, `is_installed`, `is_renting` and `is_returning` themselves.
- Clients may repeat the same logic. If several settle on the same rule, that is the time to reconsider adding it here.
