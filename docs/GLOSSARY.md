# Barcelona Bicing

The language for describing Bicing stations and what is available at them. It is shared by this repository and the projects that consume it.

## Stations

**Station**:
A Bicing docking location, identified by its station ID.
_Avoid_: Stop, dock (a dock is one slot within a station)

**Station ID**:
The identifier Bicing's platform gives a station, and the only one that establishes a station's identity.
_Avoid_: Station number, code

**City station number**:
The city's own number for a station (called `obcn` or `short_name` upstream). It is an attribute, not an identity, and can differ from the station ID.
_Avoid_: Station ID, obcn

**Station in service**:
A station that Bicing reports as installed, renting and accepting returns. It can still have no available bikes or docks.
_Avoid_: Working station, usable station, active station

**Uninstalled station**:
A station that Bicing's platform lists but reports as not installed. This says nothing about whether it will open: it may be a future, merged or former station.
_Avoid_: Planned station

## Availability

**Available bike**:
A bike docked at a station and not disabled.
_Avoid_: Total bikes

**Disabled bike**:
A bike docked at a station that cannot be rented.
_Avoid_: Unavailable bike, broken bike

**Available dock**:
An empty dock at a station that can accept a returned bike.
_Avoid_: Free slot
