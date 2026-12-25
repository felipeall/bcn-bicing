# Report station data without interpreting it

The SDK and backend serve consumers with different needs: an app wants stations that are usable now, while an analytics project wants every station, including broken ones. We therefore return what Bicing reports, tidied into one model, and leave judgements to clients: there is no stale flag, no "usable station", no correction of counts that disagree, and no `nearby` route.

## Consequences

- Clients must check `last_reported`, `is_installed`, `is_renting` and `is_returning` themselves. A station can show available docks while refusing returns.
- Clients may repeat the same logic. If several settle on the same rule, that is the time to reconsider adding it here.
- Renaming fields, parsing the district, using its official name and grouping vehicle types into mechanical and e-bike are allowed, because they restate the data without judging it.
