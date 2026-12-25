# SDK: `bcn-bicing`

## Install

From a Git tag. The repository is private, so you need SSH access to it:

```sh
uv add "bcn-bicing @ git+ssh://git@github.com/felipeall/bcn-bicing.git@v0.1.0#subdirectory=sdk"
```

Requires Python 3.12 or later.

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

Both clients have the same methods.

| Method | Returns |
|---|---|
| `get_stations()` | `list[Station]`, joined from all three feeds |
| `get_station_information()` | `list[StationInformation]` |
| `get_station_status()` | `list[StationStatus]` |
| `get_vehicle_types()` | `list[VehicleType]` |

The last three let the backend cache each feed for a different time. `build_stations(information, statuses, vehicle_types)` joins their results. Treat those three types as opaque: they follow Bicing's feeds and can change. Most users only need `get_stations()`.

Constructor option: `timeout`, in seconds, 10 by default. It limits each network step, such as connecting or waiting for data, not the whole call.

Outside a `with` block, call `client.close()` or `await client.aclose()` when finished.

The async client works with `asyncio` and makes the three requests of `get_stations()` at the same time.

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

All errors inherit from `BicingError`.

| Error | Meaning |
|---|---|
| `BicingDataError` | Bicing answered with data of an unexpected shape. The whole call fails, so stations are never dropped silently |
| `BicingUnavailableError` | Network failure, timeout or an HTTP error status |
