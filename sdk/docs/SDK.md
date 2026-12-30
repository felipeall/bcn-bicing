# SDK: `bcn-bicing`

## Install

```sh
uv add bcn-bicing   # or: pip install bcn-bicing
```

Requires Python 3.12 or later.

## Choosing a provider

The main client has a client inside it for each provider. The same information is often in several, and each keeps its own shape. To get complete stations from GBFS 3.0, join its feeds with [`build_stations`](#helpers).

**Import only from `bcn_bicing`**, as in these examples. Whatever its `__init__.py` and those of its providers export is public. Anything else can move or change in any version.

Every provider has a module of the same name with its types, for type hints:

```python
from bcn_bicing import gbfs, smou


def total(tickets: list[smou.Ticket]) -> float: ...  # from client.smou.tickets()


def in_service(station: gbfs.v2.StationStatus) -> bool: ...  # from client.gbfs.v2.station_status()
```

| Client | Where it reads | Needs |
|---|---|---|
| `client.gbfs.v3`, `.v2`, `.v1` | Bicing's feeds, in each version of the GBFS standard | 🟢 Nothing |
| `client.website` | Bicing's website | 🟢 Nothing |
| `client.maps` | The maps in the SMOU app, with AMBici too | 🟢 Nothing |
| `client.smou` | SMOU: predictions and lists | 🟢 Nothing |
| `client.smou` | SMOU: your account, plans, tickets and more | 🟡 Sign-in |
| `client.bicing` | Bicing: your profile and trips, reserving and unlocking | 🔴 Sign-in + API key |

You sign in once, with `client.sign_in()`, for both `smou` and `bicing`. The client sends the session only to those two, and the API key only to `bicing`. Without what it needs, a method raises `BicingAuthError` before sending anything.

The tables below also give the route behind each method. All are `GET` unless marked `POST`. `{user_id}` comes from the session, and other gaps from what you pass in. [Routes](./ROUTES.md) has each one's quirks.

## Usage

```python
from bcn_bicing import BicingClient

with BicingClient() as client:
    statuses = client.gbfs.v3.station_status()
```

```python
from bcn_bicing import AsyncBicingClient

async with AsyncBicingClient() as client:
    statuses = await client.gbfs.v3.station_status()
```

Each call sends one request. The clients never poll, cache or retry, so keep an answer rather than asking for it again.

## The client

`BicingClient` and `AsyncBicingClient` have the same providers and methods. Besides the providers, they have:

Routes start with `https://api.bsmsa.eu/ext/srvl/bsm/maas/app`.

| Needs | Method | Route | Returns |
|---|---|---|---|
| 🟢 Email and password | `sign_in(email, password)` | `POST /v5/oauth/token` | `Session` |
| 🟢 A refresh token | `refresh_session()` | `POST /v5/oauth/token` | `Session` |

Constructor options, all optional:

- `api_key`: the official app's key for Bicing, which only `client.bicing` needs. The SDK does not include it, and Bicing does not hand it out. Space around it is ignored.
- `session`: a session from an earlier sign-in.
- `timeout`: in seconds, 10 by default. It limits each network step, such as connecting or waiting for data, not the whole call.

Outside a `with` block, call `client.close()` or `await client.aclose()` when finished.

The async client works with `asyncio`.

## Helpers

Helpers work on what the providers return. They are optional, and never send a request.

### `build_stations(information, statuses, vehicle_types)`

GBFS splits each station over three feeds: where it is, what is at it now, and which of its bikes are electric. This joins them into a list of [`Station`](#station).

```python
from bcn_bicing import BicingClient, build_stations

with BicingClient() as client:
    feeds = client.gbfs.v3
    stations = build_stations(
        feeds.station_information(), feeds.station_status(), feeds.vehicle_types()
    )
```

With the async client, ask for the three at the same time:

```python
information, statuses, vehicle_types = await asyncio.gather(
    feeds.station_information(), feeds.station_status(), feeds.vehicle_types()
)
stations = build_stations(information, statuses, vehicle_types)
```

- It takes answers from `client.gbfs.v3` only.
- A station that is in only one of the first two feeds is left out.
- Locations rarely change. To refresh the counts, ask for `station_status()` again and join it with the other two answers.

### `find_nearest(stations, lat, lon, k=5, in_service=False)`

Returns the `k` stations closest to a location, closest first, from the list that `build_stations` made.

```python
from bcn_bicing import find_nearest

for nearest in find_nearest(stations, lat=41.3870, lon=2.1700):
    print(nearest.distance_m, nearest.station.name, nearest.station.bikes.ebike)
```

- Each `NearestStation` has `distance_m`, in whole metres and in a straight line, and `station`, a [`Station`](#station).
- `in_service=True` keeps only stations that are installed, renting and accepting returns. They can still have no bikes or docks.

## GBFS

The open standard for bike-share data. Bicing offers three versions, and they differ:

| | 3.0 | 2.3 | 1.1 |
|---|---|---|---|
| Text | Every language at once | One language | One language |
| `altitude` and `status` | No | Yes | Yes |
| Bikes by type | Yes | Yes | Mechanical and e-bike totals |
| Totals of bikes and stations | No | Yes | Yes |
| Prices by the minute | Yes | Yes | No |

`language` is `ca`, `en`, `es`, `fr` or `nl`: the type is `gbfs.Language`. Methods return what is inside each feed, without its `last_updated`, `ttl` and `version`. Models are in `gbfs.v3`, `gbfs.v2` and `gbfs.v1`, with `from bcn_bicing import gbfs`.

```python
with BicingClient() as client:
    for station in client.gbfs.v2.station_information(language="ca"):
        print(station.name, station.altitude)
```

### `client.gbfs.v3`

Routes start with `https://barcelona.publicbikesystem.net/customer/gbfs/v3.0`.

| Needs | Method | Route | Returns | What it is |
|---|---|---|---|---|
| 🟢 Nothing | `feeds()` | `/gbfs.json` | `list[gbfs.v3.FeedLink]` | The feeds this version offers |
| 🟢 Nothing | `versions()` | `/gbfs_versions` | `list[gbfs.v3.Version]` | The GBFS versions that Bicing offers |
| 🟢 Nothing | `station_information()` | `/station_information` | `list[gbfs.v3.StationInformation]` | Where every station is |
| 🟢 Nothing | `station_status()` | `/station_status` | `list[gbfs.v3.StationStatus]` | What is at every station now |
| 🟢 Nothing | `vehicle_types()` | `/vehicle_types` | `list[gbfs.v3.VehicleType]` | The types of bike |
| 🟢 Nothing | `system_information()` | `/system_information` | `gbfs.v3.SystemInformation` | Facts about Bicing itself |
| 🟢 Nothing | `pricing_plans()` | `/system_pricing_plans` | `list[gbfs.v3.PricingPlan]` | What each plan costs |
| 🟢 Nothing | `regions()` | `/system_regions` | `list[dict[str, Any]]` | The regions. Always empty when we looked |
| 🟢 Nothing | `geofencing_zones()` | `/geofencing_zones` | `dict[str, Any]` | The zones with special rules. Always empty when we looked |

### `client.gbfs.v2`

Routes start with `https://barcelona.publicbikesystem.net/customer/gbfs/v2`.

| Needs | Method | Route | Returns | What it is |
|---|---|---|---|---|
| 🟢 Nothing | `feeds(language="en")` | `/gbfs.json` | `list[gbfs.v2.FeedLink]` | The feeds this version offers |
| 🟢 Nothing | `versions()` | `/gbfs_versions` | `list[gbfs.v2.Version]` | The GBFS versions that Bicing offers |
| 🟢 Nothing | `station_information(language="en")` | `/{language}/station_information` | `list[gbfs.v2.StationInformation]` | Where every station is |
| 🟢 Nothing | `station_status(language="en")` | `/{language}/station_status` | `list[gbfs.v2.StationStatus]` | What is at every station now |
| 🟢 Nothing | `vehicle_types(language="en")` | `/{language}/vehicle_types` | `list[gbfs.v2.VehicleType]` | The types of bike |
| 🟢 Nothing | `system_information(language="en")` | `/{language}/system_information` | `gbfs.v2.SystemInformation` | Facts about Bicing itself |
| 🟢 Nothing | `pricing_plans(language="en")` | `/{language}/system_pricing_plans` | `list[gbfs.v2.PricingPlan]` | What each plan costs |
| 🟢 Nothing | `regions(language="en")` | `/{language}/system_regions` | `list[dict[str, Any]]` | The regions. Always empty when we looked |
| 🟢 Nothing | `geofencing_zones(language="en")` | `/{language}/geofencing_zones` | `dict[str, Any]` | The zones with special rules. Always empty when we looked |

### `client.gbfs.v1`

Routes start with `https://barcelona.publicbikesystem.net/ube/gbfs/v1`.

| Needs | Method | Route | Returns | What it is |
|---|---|---|---|---|
| 🟢 Nothing | `feeds(language="en")` | `/` | `list[gbfs.v1.FeedLink]` | The feeds this version offers |
| 🟢 Nothing | `station_information(language="en")` | `/{language}/station_information` | `list[gbfs.v1.StationInformation]` | Where every station is |
| 🟢 Nothing | `station_status(language="en")` | `/{language}/station_status` | `list[gbfs.v1.StationStatus]` | What is at every station now |
| 🟢 Nothing | `system_information(language="en")` | `/{language}/system_information` | `gbfs.v1.SystemInformation` | Facts about Bicing itself |
| 🟢 Nothing | `pricing_plans(language="en")` | `/{language}/system_pricing_plans` | `list[gbfs.v1.PricingPlan]` | What each plan costs |
| 🟢 Nothing | `regions(language="en")` | `/{language}/system_regions` | `list[dict[str, Any]]` | The regions. Always empty when we looked |

## Website

Models are in `website`, with `from bcn_bicing import website`.

Routes start with `https://www.bicing.barcelona`.

| Needs | Method | Route | Returns | What it is |
|---|---|---|---|---|
| 🟢 Nothing | `stations()` | `/get-stations` | `list[website.Station]` | Every station, as the website's map shows it |

## Maps

Models are in `maps`, with `from bcn_bicing import maps`.

Routes start with `https://api.bsmsa.eu/ext/srvl/bsm/smou/maps`.

| Needs | Method | Route | Returns | What it is |
|---|---|---|---|---|
| 🟢 Nothing | `station_availability()` | `/api-pois/bicing/stations/availability` | `list[maps.StationAvailability]` | What is at every station now, as the app shows it |
| 🟢 Nothing | `bicing_stations()` | `/geoserver/maas/ows?typeName=maas:POI_BICING_V1` | `list[maps.BicingStation]` | Every Bicing station, with its altitude and status |
| 🟢 Nothing | `ambici_stations()` | `/geoserver/maas/ows?typeName=maas:POI_AMBICI_V1` | `list[maps.AmbiciStation]` | Every station of AMBici, the metropolitan bikes |

The last two also send the fixed parameters of a map request: `service`, `version`, `request` and `outputFormat`.

## SMOU

Models are in `smou`, with `from bcn_bicing import smou`. The account ones are listed [below](#account-models).

```python
with BicingClient() as client:
    client.sign_in("you@example.com", "your password")
    print(client.smou.ride_stats().total_trips)
```

Routes start with `https://api.bsmsa.eu/ext/srvl/bsm/maas/app`.

| Needs | Method | Route | Returns | What it is |
|---|---|---|---|---|
| 🟢 Nothing | `bike_probabilities(at)` | `/bicing-api/bicing-dispo/probability-predictions?timestamp=` | `list[Prediction]` | The predicted chance, from 0 to 1, of finding a bike at each station |
| 🟢 Nothing | `predicted_bikes(at)` | `/bicing-api/bicing-dispo/occupation-predictions?timestamp=` | `list[Prediction]` | The predicted number of bikes at each station |
| 🟢 Nothing | `app_settings()` | `/v5/appInit` | `smou.AppSettings` | The settings of the SMOU app |
| 🟢 Nothing | `web_settings()` | `/v5/webInit` | `list[smou.Setting]` | The settings of SMOU's website |
| 🟢 Nothing | `cities()` | `/v5/cities` | `list[smou.City]` | The cities that SMOU shows |
| 🟢 Nothing | `countries()` | `/v5/countries` | `list[smou.Country]` | The countries that SMOU knows |
| 🟢 Nothing | `services()` | `/v5/services` | `list[smou.Service]` | SMOU's services, such as Bicing and parking |
| 🟢 Nothing | `zone_types()` | `/v5/zoneTypes` | `list[smou.ZoneType]` | The types of zone, such as parking zones |
| 🟢 Nothing | `privacy_policies()` | `/v5/privacyPolicies` | `list[smou.PrivacyPolicy]` | SMOU's privacy policies |
| 🟢 Nothing | `service_conditions()` | `/v5/serviceConditions` | `list[smou.ServiceCondition]` | The terms of each service |
| 🟡 Sign-in | `all_cities()` | `/v5/cities/all` | `list[smou.City]` | Every city, including those that SMOU does not show |
| 🟡 Sign-in | `electric_groups()` | `/v5/electricGroups` | `list[smou.ElectricGroup]` | The groups of electric vehicle |
| 🟡 Sign-in | `card_statuses()` | `/v5/creditcardStatus` | `list[smou.CardStatus]` | The states that a payment card can have |
| 🟡 Sign-in | `ticket_types()` | `/v5/ticketTypes` | `list[smou.TicketType]` | The types of ticket |
| 🟡 Sign-in | `keys()` | `/v5/pbscproxy/keys` | `list[Key]` | The account's Bicing cards and virtual keys |
| 🟡 Sign-in | `subscriptions()` | `/v5/pbscproxy/subscriptions` | `list[Subscription]` | Current and past Bicing plans |
| 🟡 Sign-in | `ride_stats()` | `/v5/pbscproxy/stats` | `RideStats` | The account's Bicing totals |
| 🟡 Sign-in | `bicing_link()` | `/bicing-api/bicing/info/{user_id}` | `smou.BicingLink` | How the SMOU account is linked to Bicing |
| 🟡 Sign-in | `user()` | `/v5/users/{user_id}` | `User` | The SMOU account |
| 🟡 Sign-in | `active_services()` | `/v5/users/{user_id}/services` | `list[smou.Service]` | The services that the account uses |
| 🟡 Sign-in | `services_status()` | `/v5/services/all/status` | `ServicesStatus` | What is in use now in each service |
| 🟡 Sign-in | `service_status(service)` | `/v5/services/{service}/status` | `ServiceStatus` | What is in use now in one service |
| 🟡 Sign-in | `payment_status()` | `/v5/users/{user_id}/paymentStatus` | `PaymentStatus` | What is owed to each service |
| 🟡 Sign-in | `paid_subscriptions(service_id=4)` | `/v5/subscriptions?serviceId=` | `list[smou.PaidSubscription]` | Subscriptions to one service, with their cost. Bicing is service 4 |
| 🟡 Sign-in | `charging_plans()` | `/v5/services/endolla/subscriptions` | `list[smou.ChargingPlan]` | The plans of Endolla, the city's car chargers |
| 🟡 Sign-in | `tickets()` | `/v5/tickets` | `list[Ticket]` | The charges from every service |
| 🟡 Sign-in | `vehicles()` | `/v5/vehicles` | `list[PrivateVehicle]` | The person's own vehicles |
| 🟡 Sign-in | `payment_cards()` | `/payments-api/creditcards` | `list[PaymentCard]` | The saved payment cards |
| 🟡 Sign-in | `bookmarks()` | `/bookmarks-api/bookmarks` | `list[Bookmark]` | The saved places |
| 🟡 Sign-in | `legal()` | `/v5/users/{user_id}/legal` | `smou.Legal` | The policies, terms and consents, and which the account accepted |
| 🟡 Sign-in | `bsm_legal()` | `/v5/users/{user_id}/legal/bsm` | `smou.Legal` | The same as ``legal``, from SMOU's route for its operator, BSM |
| 🟡 Sign-in | `accepted_condition(service_id=4)` | `/v5/users/{user_id}/serviceConditions/service/{service_id}` | `smou.ServiceCondition` | The terms of one service, and whether the account accepted them |
| 🟡 Sign-in | `movements()` | `/v5/movements` | `list[dict[str, Any]]` | Movements. Always empty when we looked, so the fields are unknown |
| 🟡 Sign-in | `vehicle_cards()` | `/v5/veCards` | `list[dict[str, Any]]` | Vehicle cards. Always empty when we looked, so the fields are unknown |
| 🟡 Sign-in | `incident_subjects()` | `/v5/incidences/subjects` | `list[dict[str, Any]]` | The subjects of incident reports. Always empty when we looked |

- `at` is a `datetime` with a time zone. A `Prediction` has `station_id`, `at` and `value`, and includes some stations that GBFS does not.
- **Use predictions only for the next 45 minutes or so.** SMOU answers for later times too, but then every station has a chance of 1, even empty ones, and the number of bikes is roughly the current count. See [Routes](./ROUTES.md#predictions).
- `service` is `agilpark`, `apparkb` or `endolla`: the type is `smou.ServiceName`. SMOU writes the first as `agilPark` in the route.
- `tickets()` often raises `BicingUnavailableError`, because SMOU often sends an incomplete answer. Try again.
- In `payment_status()`, `-1` means that nothing is owed.

## Bicing account

```python
with BicingClient(api_key="...") as client:
    client.sign_in("you@example.com", "your password")
    for trip in client.bicing.trips():
        print(trip.start_time, trip.start_station_name, trip.final_price)
```

Routes start with `https://barcelona.publicbikesystem.net/customer/v3`.

| Needs | Method | Route | Returns | What it is |
|---|---|---|---|---|
| 🔴 Sign-in + API key | `profile()` | `/profile` | `Profile` | The Bicing account, and what it may do right now |
| 🔴 Sign-in + API key | `trips(period="all", page=1)` | `/profile/trips?period=&page=` | `list[Trip]` | One page of up to 50 trips |
| 🔴 Sign-in + API key | `open_trips()` | `/profile/trips?open=True&period=thismonth` | `list[Trip]` | The rides in progress. One that began last month may be missing |
| 🔴 Sign-in + API key | `trip(trip_id)` | `/profile/trips/{trip_id}` | `Trip` | One trip |
| 🔴 Sign-in + API key | `keys()` | `/profile/keys` | `list[Key]` | The account's cards and virtual keys. SMOU has them too, without the API key |
| 🔴 Sign-in + API key | `subscriptions()` | `/profile/subscriptions` | `list[Subscription]` | Current and past plans. SMOU has them too, without the API key |
| 🔴 Sign-in + API key | `reservations()` | `/profile/reservations` | `list[Reservation]` | The current reservations |
| 🔴 Sign-in + API key | `reserve(station_id, bike_type)` | `POST /profile/reservations` | `Reservation` | Reserve a bike |
| 🔴 Sign-in + API key | `unlock(qr_code, lat, lon)` | `POST /bikes/{qr_code}/geofence-unlock` | `UnlockResult` | Ask Bicing to unlock the bike with this QR code, which starts a ride |

- Each page of `trips()` lists its oldest trip first, although page 1 has the newest trips. A page past the end is empty.
- `trip()` raises `BicingUnavailableError` for an unknown ID, because Bicing answers with a server error.
- The profile's own token, one-time-password secret and national ID are left out.

### Reserving and unlocking

**`unlock` has not been tested against Bicing.** It follows a request that someone else captured from the official app. `reserve` has been tested with one accepted e-bike reservation.

```python
from bcn_bicing import bicing

reservation = client.bicing.reserve("1", bicing.BikeType.EBIKE)  # or MECHANICAL
if reservation.accepted:
    print(reservation.seconds_left)
elif reservation.accepted is None:
    print("Unclear: check client.bicing.reservations()")
```

- A reservation lasts about 5 minutes: `seconds_left` was 319. It cannot be cancelled, and Bicing counts a strike if it is not used in time.
- **Check `reservation.accepted`.** Bicing refuses a reservation without an HTTP error, so nothing is raised. It is `True`, `False`, or `None` for an answer we do not know, when a bike may be held.
- `unlock` only confirms that the request was sent. `open_trips()` shows whether the ride started. It asks for this month's trips, as the official app does, so around the end of a month check `trips()` too.
- **After any error, the action may still have happened**, not only after a timeout: the answer can be lost or unreadable. Check `reservations()` or `open_trips()` before trying again.

## Sessions

The client keeps the session, not the password. A session lasts 24 hours, until `expires_at`, and is never refreshed on its own. Refreshing works only until a fixed date a few days away, and then the person must sign in again. To reuse one, save `client.session.model_dump_json()`, read it with `Session.model_validate_json()`, and pass it as `BicingClient(session=...)`. **Store it like a password.**

We do not know whether signing in works for accounts with two-step verification.

## Account models

Each is in the module of the provider that returns it, such as `smou.Ticket` or `bicing.Trip`. `Key` and `Subscription` are in both, and are the same. `Session` is in `bcn_bicing` itself. Durations are in seconds, trip prices are in euros, and every time has a time zone. `birth_date` is a date. **Bold** fields are always present. Any other can be `None`, or an empty list where it holds a list.

| Model | Fields |
|---|---|
| `Session` | **`user_id`**, **`access_token`**, `refresh_token`, **`expires_at`** |
| `Profile` | **`id`**, `username`, `email`, `phone_number`, `plan` (`Subscription`), `keys` (`list[Key]`), `virtual_key`, `suspended`, `can_reserve`, `can_rent`, `can_rent_ebike`, `must_update_credit_card`, `has_pending_checkout` |
| `Subscription` | **`id`**, **`plan_id`**, `plan_name`, `type`, `status`, `start_time`, `end_time`, `auto_renew`, `max_bikes` |
| `Key` | `msnbc` and `msnemb` (Bicing's names, meaning unknown), `type`, `activation_status` |
| `Trip` | **`id`**, **`open`**, **`start_time`**, `start_station_id`, `start_station_name`, `end_time`, `end_station_id`, `end_station_name`, `duration`, `price`, `discount`, `final_price`, `co2_savings`, `product_name`, `can_end_ride_now`, `bike` (`TripBike`) |
| `TripBike` | `id`, `city_bike_number`, `qr_code`, `model`, `propulsion_type`, `battery_percent` |
| `RideStats` | **`total_trips`**, `trip_duration`, `average_trip_duration`, `total_trips_this_year`, `trip_duration_this_year`, `average_trip_duration_this_year` |
| `Reservation` | `id`, `station_id`, `reserved_at`, `seconds_left`, `strikes`, `status`, `trip_id`, `bike_type`, and the property `accepted` |
| `UnlockResult` | **`code`**, `message` |
| `User` | **`user_id`**, `full_name`, `first_name`, `last_name`, `email`, `locale`, `mobile_prefix`, `mobile_phone`, `birth_date`, `registration_date` |
| `ServicesStatus` | `bicing` (`BicingStatus`), and `apparkb`, `agilpark`, `endolla`, `residents`, `taxi` (`ServiceStatus`) |
| `BicingStatus` | **`active`**, `status`, `suspended`, `suspension_reason`, `plan_id`, `virtual_key` |
| `ServiceStatus` | **`active`**, `active_ticket_id`, `active_tickets_ids` |
| `PaymentStatus` | **`unpaids`**, and `apparkb`, `agilpark`, `endolla`, `residents`, `taxi` (`Unpaid`) |
| `Unpaid` | `amount`, `ticket_id`, `ticket_list`, `reason` |
| `Ticket` | **`id`**, `ref_code` (for Bicing, the trip's ID), `service` (`TicketService`), `type` and `status` (`TicketKind`), `amount`, `start_date`, `stop_date`, `location`, `plate_number` |
| `TicketService` | **`service_id`**, `name` |
| `TicketKind` | **`id`**, `description` |
| `PrivateVehicle` | **`id`**, `plate_number`, `alias`, `ecological_tag`, `international`, `registration_date` |
| `PaymentCard` | **`id`**, `number` (partly hidden), `expiration_date`, `provider`, `default` |
| `Bookmark` | **`id`**, `type_id`, `section_id`, `place_id`, `description`, `address`, `lat`, `lon` |

`bicing.TripPeriod`, for `trips`, is `today`, `thisweek`, `thismonth`, `lastmonth`, `thisyear`, `lastyear` or `all`.

An open trip has no end, and its `duration` stays 0: count from `start_time`.

## Station

| Field | Type | Notes |
|---|---|---|
| `id` | `str` | Station ID, the only identity |
| `city_station_number` | `str \| None` | Can differ from `id` |
| `name` | `str` | |
| `address` | `str \| None` | |
| `post_code` | `str \| None` | |
| `district` | `Area \| None` | `code` and `name`, with the official district name |
| `neighbourhood` | `Area \| None` | `code` and `name` |
| `lat`, `lon` | `float` | |
| `capacity` | `int \| None` | May differ from bikes plus docks |
| `is_installed` | `bool` | |
| `is_renting` | `bool` | |
| `is_returning` | `bool` | |
| `bikes.available` | `int` | |
| `bikes.mechanical` | `int` | |
| `bikes.ebike` | `int` | |
| `bikes.disabled` | `int \| None` | Not included in `available` |
| `docks.available` | `int` | |
| `docks.disabled` | `int \| None` | |
| `last_reported` | `datetime` | Always has a time zone |

Models are immutable.

### What to watch for

- **Counts alone do not mean a station is usable.** Check `is_renting` before sending someone to collect a bike, and `is_returning` before sending them to return one.
- **Old data looks like current data.** Check `last_reported` and choose your own limit.
- **`mechanical` and `ebike` may not add up to `available`.**
- **A station in only one feed is left out.** This can happen briefly when Bicing adds or removes one.

## Errors

All errors about an answer inherit from `BicingError`. Messages about an account hold the service's error code, but not your details, IDs or its free text. The errors do not keep the request either.

**httpx's own log does show addresses.** At the `INFO` level it writes every address, including your user ID, trip IDs and a bike's QR code. If you collect logs, raise its level: `logging.getLogger("httpx").setLevel(logging.WARNING)`.

| Error | Meaning |
|---|---|
| `BicingDataError` | Bicing answered with data of an unexpected shape. The whole call fails, so stations are never dropped silently |
| `BicingUnavailableError` | Network failure, timeout, an incomplete answer or an HTTP error status, which is in `status_code` |
| `BicingAuthError` | The sign-in, session or API key is missing or was refused. In `status_code`, 403 from Bicing means the API key, 401 usually means the session, and `None` that nothing was sent |

Input that cannot be right, such as a time without a time zone or a malformed API key, raises Pydantic's `ValidationError` before anything is sent.
