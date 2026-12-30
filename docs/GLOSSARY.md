# Barcelona Bicing

The language for describing Bicing stations, what is available at them, and the accounts that use them. It is shared by this repository and the projects that consume it.

## Providers

**Provider**:
A place that Bicing data comes from, such as one version of GBFS, the website or SMOU. Providers can disagree, and none is the correct one. Each is a package in the SDK's `providers/` folder.
_Avoid_: Source, domain

**Provider client**:
The part of the main client that holds one provider's methods, such as `client.smou`.
_Avoid_: Section, resource

**GBFS**:
The open standard for bike-share feeds. Bicing offers versions 1.1, 2.3 and 3.0.
_Avoid_: Bicing API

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

**Prediction**:
What SMOU expects at one station at one time: the chance of finding a bike, or the number of bikes.
_Avoid_: Forecast of our own, live data

## Accounts

**SMOU**:
The city's mobility app, and the account that people use to rent Bicing bikes.
_Avoid_: Bicing app

**Session**:
Proof that someone signed in to a SMOU account. It works for Bicing too, until it expires.
_Avoid_: Login, API key

**API key**:
The official app's key, which Bicing's own account routes need as well as a session. It identifies the app, not a person.
_Avoid_: Token, password

**Key**:
A Bicing card, or its virtual version, that belongs to an account. It is not the API key.
_Avoid_: API key, pass

**Plan**:
What Bicing sells, such as Tarifa Plana.
_Avoid_: Subscription, product

**Subscription**:
One person's plan, from its start to its end.
_Avoid_: Plan, membership

**Ticket**:
A charge from any SMOU service, including a Bicing trip.
_Avoid_: Trip, receipt

**Private vehicle**:
A person's own vehicle, saved in SMOU for services such as parking.
_Avoid_: Vehicle, bike

**Trip**:
One ride, from unlocking a bike to docking it. It is open until the bike is docked.
_Avoid_: Journey, rental

**Reservation**:
A bike held at a station for a few minutes. It cannot be cancelled.
_Avoid_: Booking

**Strike**:
What Bicing counts when a reservation is not used in time.
_Avoid_: Penalty, fine

**City bike number**:
The number painted on a bike (called `obcn` upstream). It is not the code that unlocks it.
_Avoid_: Bike ID, QR code
