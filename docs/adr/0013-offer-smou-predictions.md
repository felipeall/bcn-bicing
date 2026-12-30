# Offer SMOU's predictions

## Status

Accepted. Replaces the part of [ADR 0004](./0004-live-station-data-only.md) about forecasts.

## Context

SMOU predicts how likely each station is to have a bike, and how many, for a given time. We left this out because it was undocumented and its accuracy was unknown. It needs no account, and answers reliably when the time is written the way it expects.

## Decision

The SDK will offer both predictions as SMOU reports them, apart from the station model. The HTTP API stays limited to live stations.

## Consequences

- Projects can plan about 45 minutes ahead without building a forecast. For later times SMOU still answers, but not with a real forecast.
- We cannot say how accurate the predictions are.
- They include stations that the live feeds do not list, so callers must expect unknown station IDs.
