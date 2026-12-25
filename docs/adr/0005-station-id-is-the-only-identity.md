# Use the station ID as the only identity

## Status

Accepted

## Context

Every station has two numbers: the station ID from Bicing's platform, and the city's own number. They differ at 19 stations, and one station's city number can be another station's ID. For example, 537 is the ID of one station and the city number of station 603.

The station ID is the key in all of Bicing's feeds.

## Decision

We will identify stations by station ID only. The city station number is returned as an ordinary field and is never accepted as an ID.

## Consequences

- Looking up a station can never return the wrong one because of a clash between the two numbers.
- People who know only the city's number must find it in the station list.
