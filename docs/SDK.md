# SDK: `bcn-bicing`

## Install

```sh
uv add bcn-bicing   # or: pip install bcn-bicing
```

Requires Python 3.12 or later.

## What needs what

| You want | Client | Needs |
|---|---|---|
| Stations and predictions | `BicingClient` | 🟢 Nothing |
| Your plans, cards, ride totals and SMOU account | `BicingAccountClient` | 🟡 SMOU sign-in |
| Your profile and trips, and reserving or unlocking a bike | `BicingAccountClient` | 🔴 SMOU sign-in and Bicing's API key |

Every method is listed with what it needs under [Client methods](#client-methods) and [Account methods](#account-methods). [Routes](./ROUTES.md) has the addresses behind them.

## Usage

```python
from bcn_bicing import BicingClient

with BicingClient() as client:
    stations = client.get_stations()
```

```python
from bcn_bicing import AsyncBicingClient

async with AsyncBicingClient() as client:
    stations = await client.get_stations()
```

Each call fetches from Bicing. The clients never poll, cache or retry. `get_stations()` makes three requests, so call it once and look stations up in the result.

## Client methods

🟢 `BicingClient` and `AsyncBicingClient` need **nothing**: no sign-in and no API key. Both have the same methods.

| Method | Returns |
|---|---|
| `get_stations()` | `list[Station]`, joined from all three feeds |
| `get_station_information()` | `list[StationInformation]` |
| `get_station_status()` | `list[StationStatus]` |
| `get_vehicle_types()` | `list[VehicleType]` |
| `get_bike_probabilities(at)` | `list[Prediction]`: SMOU's chance, from 0 to 1, of finding a bike |
| `get_predicted_bikes(at)` | `list[Prediction]`: SMOU's expected number of bikes |

The three methods for single feeds let the backend cache each feed for a different time. `build_stations(information, statuses, vehicle_types)` joins their results. Treat those three types as opaque: they follow Bicing's feeds and can change. Most users only need `get_stations()`.

`at` is a `datetime` with a time zone. A `Prediction` has `station_id`, `at` and `value`. Predictions include some stations that `get_stations()` does not.

Constructor option: `timeout`, in seconds, 10 by default. It limits each network step, such as connecting or waiting for data, not the whole call.

Outside a `with` block, call `client.close()` or `await client.aclose()` when finished.

The async client works with `asyncio` and makes the three requests of `get_stations()` at the same time.

## Account methods

```python
from bcn_bicing import BicingAccountClient

with BicingAccountClient(api_key="...") as client:
    client.sign_in("you@example.com", "your password")
    for trip in client.get_trips():
        print(trip.start_time, trip.start_station_name, trip.final_price)
```

`AsyncBicingAccountClient` has the same methods. `api_key` is optional: only the methods marked 🔴 need it.

| Needs | Method | Returns |
|---|---|---|
| 🟢 Email and password | `sign_in(email, password)` | `Session` |
| 🟢 A refresh token | `refresh_session()` | `Session` |
| 🟡 Sign-in | `get_keys()` | `list[Key]` |
| 🟡 Sign-in | `get_subscriptions()` | `list[Subscription]` |
| 🟡 Sign-in | `get_ride_stats()` | `RideStats` |
| 🟡 Sign-in | `get_user()` | `User` |
| 🟡 Sign-in | `get_services_status()` | `ServicesStatus` |
| 🟡 Sign-in | `get_payment_status()` | `PaymentStatus` |
| 🟡 Sign-in | `get_tickets()` | `list[Ticket]` |
| 🟡 Sign-in | `get_vehicles()` | `list[PrivateVehicle]` |
| 🟡 Sign-in | `get_payment_cards()` | `list[PaymentCard]` |
| 🟡 Sign-in | `get_bookmarks()` | `list[Bookmark]` |
| 🔴 Sign-in + API key | `get_profile()` | `Profile` |
| 🔴 Sign-in + API key | `get_trips(period="all", page=1)` | `list[Trip]`, up to 50 |
| 🔴 Sign-in + API key | `get_open_trips()` | `list[Trip]` |
| 🔴 Sign-in + API key | `get_trip(trip_id)` | `Trip` |
| 🔴 Sign-in + API key | `get_reservations()` | `list[Reservation]` |
| 🔴 Sign-in + API key | `reserve(station_id, bike_type)` | `Reservation` |
| 🔴 Sign-in + API key | `unlock(qr_code, lat=, lon=)` | `UnlockResult` |

**The API key** is the official app's key for Bicing. The SDK does not include it, and Bicing does not hand it out. Space around it is ignored.

### Sessions

The client keeps the session, not the password. A session lasts 24 hours, until `expires_at`, and is never refreshed on its own. To reuse one, save `client.session.model_dump_json()`, read it with `Session.model_validate_json()`, and pass it as `BicingAccountClient(session=...)`. **Store it like a password.**

We do not know whether signing in works for accounts with two-step verification.

### Reserving and unlocking

**`unlock` has not been tested against Bicing.** It follows a request that someone else captured from the official app. `reserve` has been tested with one accepted e-bike reservation.

```python
from bcn_bicing import BikeType

reservation = client.reserve("1", BikeType.EBIKE)  # or MECHANICAL
if reservation.accepted:
    print(reservation.seconds_left)
elif reservation.accepted is None:
    print("Unclear: check get_reservations()")
```

- A reservation lasts about 5 minutes: `seconds_left` was 319. It cannot be cancelled, and Bicing counts a strike if it is not used in time.
- **Check `reservation.accepted`.** Bicing refuses a reservation without an HTTP error, so nothing is raised. It is `True`, `False`, or `None` for an answer we do not know, when a bike may be held.
- `unlock` only confirms that the request was sent. `get_open_trips()` shows whether the ride started.
- **After any error, the action may still have happened**, not only after a timeout: the answer can be lost or unreadable. Check `get_reservations()` or `get_open_trips()` before trying again.

### Account data

- Most fields can be `None`: the routes are undocumented, and we have seen one account.
- Each page of `get_trips()` lists its oldest trip first, although page 1 has the newest trips. A page past the end is empty.
- `get_trip()` raises `BicingUnavailableError` for an unknown ID, because Bicing answers with a server error.
- `get_tickets()` often raises `BicingUnavailableError`, because SMOU often sends an incomplete answer. Try again.
- In `PaymentStatus`, `-1` means that nothing is owed.
- The profile's own token, one-time-password secret and national ID are left out.

## Account models

Durations are in seconds, trip prices are in euros, and every time has a time zone. `birth_date` is a date. **Bold** fields are always present. Any other can be `None`, or an empty list where it holds a list.

| Model | Fields |
|---|---|
| `Session` | **`user_id`**, **`access_token`**, `refresh_token`, **`expires_at`** |
| `Profile` | **`id`**, `username`, `email`, `phone_number`, `plan` (`Subscription`), `keys` (`list[Key]`), `virtual_key`, `suspended`, `can_reserve`, `can_rent`, `can_rent_ebike`, `must_update_credit_card`, `has_pending_checkout` |
| `Subscription` | **`id`**, **`plan_id`**, `plan_name`, `type`, `status`, `start_time`, `end_time`, `auto_renew`, `max_bikes` |
| `Key` | `msnbc` and `msnemb` (Bicing's names, meaning unknown), `type`, `activation_status` |
| `Trip` | **`id`**, **`open`**, **`start_time`**, `start_station_id`, `start_station_name`, `end_time`, `end_station_id`, `end_station_name`, `duration`, `price`, `discount`, `final_price`, `co2_savings`, `product_name`, `can_end_ride_now`, `bike` (`TripBike`) |
| `TripBike` | `id`, `city_bike_number`, `qr_code`, `model`, `propulsion_type`, `battery_percent` |
| `RideStats` | **`total_trips`**, `trip_duration`, `average_trip_duration`, `total_trips_this_year`, `trip_duration_this_year`, `average_trip_duration_this_year` |
| `Reservation` | **`id`**, `station_id`, `reserved_at`, `seconds_left`, `strikes`, `status`, `trip_id`, `bike_type`, and the property `accepted` |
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

`TripPeriod`, for `get_trips`, is `today`, `thisweek`, `thismonth`, `lastmonth`, `thisyear`, `lastyear` or `all`.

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

All errors about an answer inherit from `BicingError`. Messages about an account hold the service's error code, but not your details, IDs or its free text.

| Error | Meaning |
|---|---|
| `BicingDataError` | Bicing answered with data of an unexpected shape. The whole call fails, so stations are never dropped silently |
| `BicingUnavailableError` | Network failure, timeout, an incomplete answer or an HTTP error status, which is in `status_code` |
| `BicingAuthError` | The sign-in, session or API key is missing or was refused. In `status_code`, 403 from Bicing means the API key, 401 usually means the session, and `None` that nothing was sent |

Input that cannot be right, such as a time without a time zone or a malformed API key, raises Pydantic's `ValidationError` before anything is sent.
