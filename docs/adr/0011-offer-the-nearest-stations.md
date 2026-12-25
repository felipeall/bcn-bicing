# Offer the nearest stations to a location

## Status

Accepted. Replaces the parts of [ADR 0001](./0001-report-dont-interpret.md) and [ADR 0008](./0008-open-read-only-api.md) that rule out searching for stations by distance.

## Context

Finding the closest stations is the most common thing an app does with this data. We left it to clients, because the full list is small and a search seemed to need a definition of a "usable" station.

It does not need one. Distance is a fact, like the station's location, so stations can be ordered by distance without judging them. Whether a station is in service is also a fact, because Bicing reports whether it is installed, renting and accepting returns. Deciding that a station is too empty, or its data too old, would still be a judgement.

## Decision

We will offer a route that returns the stations closest to a location, in a straight line, with their distance. It includes every listed station by default, and clients can ask for only those in service.

## Consequences

- Clients get the closest stations with one small request.
- Results can include stations without bikes or docks, so clients must still check them, and may need to ask for more than they show.
- Straight-line distance ignores streets and hills, so the closest station is not always the quickest to reach.
- Almost every location is different, so shared caching rarely helps this route. It still causes no extra calls to Bicing.
