# Use the station ID as the only identity

Bicing's platform has a station ID, and the city has its own number for each station. They differ at 19 stations, and one station's city number can be another's ID. Only the station ID identifies a station, because it is the key in Bicing's feeds. The city station number is returned as an ordinary field.

## Consequences

- `/stations/{id}` never falls back to the city station number, so it cannot return the wrong station.
- People who know only the city's number must look it up in the station list.
