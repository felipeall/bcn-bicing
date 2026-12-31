# Release notes

What changed in each published version of the SDK. The newest version comes first, and each section becomes the GitHub release for that version. [Development](../../docs/DEVELOPMENT.md#release-notes) describes the format.

## 1.1.0

Find the stations closest to a place, with live bikes and docks. 📍

```python
from bcn_bicing import BicingClient, build_stations, find_nearest

with BicingClient() as client:
    feeds = client.gbfs.v3
    stations = build_stations(
        feeds.station_information(), feeds.station_status(), feeds.vehicle_types()
    )

for nearest in find_nearest(stations, lat=41.3870, lon=2.1700):
    print(nearest.distance_m, nearest.station.name, nearest.station.bikes.ebike)
```

Nothing changes for code that works with 1.0.0.

### Features

* ✨ Add `find_nearest()`, which returns the closest stations and their distance in metres. PR [#6](https://github.com/felipeall/bcn-bicing/pull/6).

### Fixes

* 🐛 Fix creating a client when `NO_PROXY` has IPv6 addresses such as `[::1]` or `fd00::/8`, as in some assistants' sandboxes. It failed with `InvalidURL`. PR [#6](https://github.com/felipeall/bcn-bicing/pull/6).

### Docs

* 📝 Warn that SMOU's predictions are only useful for the next 45 minutes or so. PR [#5](https://github.com/felipeall/bcn-bicing/pull/5).
* 📝 Explain that refreshing a session only works for a few days after signing in. PR [#6](https://github.com/felipeall/bcn-bicing/pull/6).

## 1.0.0

The SDK now reads every known provider of Bicing data, and you choose which. It can also use your own SMOU and Bicing account. 🚲

```python
from bcn_bicing import BicingClient

with BicingClient() as client:
    client.gbfs.v3.station_status()  # needs nothing
    client.website.stations()  # needs nothing

    client.sign_in("you@example.com", "your password")
    client.smou.ride_stats()  # needs the sign-in
```

Every method says whether it needs nothing, a sign-in, or a sign-in and Bicing's API key. See the [SDK guide](https://github.com/felipeall/bcn-bicing/blob/main/sdk/docs/SDK.md).

**To upgrade from 0.1.1**, replace `client.get_stations()` with the new helper:

```python
from bcn_bicing import BicingClient, build_stations

with BicingClient() as client:
    feeds = client.gbfs.v3
    stations = build_stations(
        feeds.station_information(), feeds.station_status(), feeds.vehicle_types()
    )
```

The stations are the same as before.

### Breaking Changes

* 💥 Remove `get_stations()`. Join the feeds with `build_stations()` instead. PR [#3](https://github.com/felipeall/bcn-bicing/pull/3).
* 💥 Replace `get_station_information()`, `get_station_status()` and `get_vehicle_types()` with `client.gbfs.v3`. Their types are now in `gbfs.v3`, with every field of the feed. PR [#3](https://github.com/felipeall/bcn-bicing/pull/3).

### Features

* ✨ Add a client for each provider, inside the main one: `gbfs.v1`, `gbfs.v2`, `gbfs.v3`, `website`, `maps`, `smou` and `bicing`. PR [#3](https://github.com/felipeall/bcn-bicing/pull/3).
* ✨ Add signing in to a SMOU account, and reading its plans, cards, trips, tickets and more. PR [#3](https://github.com/felipeall/bcn-bicing/pull/3).
* ✨ Add reserving and unlocking a bike. Unlocking has not been tested against Bicing. PR [#3](https://github.com/felipeall/bcn-bicing/pull/3).
* ✨ Add SMOU's predictions of bikes at each station. PR [#3](https://github.com/felipeall/bcn-bicing/pull/3).
* ✨ Raise `BicingAuthError` when a sign-in, session or API key is missing or refused, and add `status_code` to errors. PR [#3](https://github.com/felipeall/bcn-bicing/pull/3).

### Fixes

* 🐛 Raise an error for an incomplete answer (HTTP 206), instead of taking it as complete. PR [#3](https://github.com/felipeall/bcn-bicing/pull/3).

## 0.1.1

First release on PyPI. 🚲

`bcn-bicing` gives you live Barcelona Bicing station data as typed Python objects:

```python
from bcn_bicing import BicingClient

with BicingClient() as client:
    stations = client.get_stations()
```

Install it with `uv add bcn-bicing` or `pip install bcn-bicing`. It needs Python 3.12 or later.

### Features

* ✨ Add `BicingClient` and `AsyncBicingClient`, with the same methods for sync and async code. Commit [39e081e](https://github.com/felipeall/bcn-bicing/commit/39e081e).
* ✨ Add a typed `Station` with its location, district, capacity, operating state, docks, and mechanical and electric bike counts. Commit [39e081e](https://github.com/felipeall/bcn-bicing/commit/39e081e).
* ✨ Raise `BicingUnavailableError` when Bicing cannot be reached and `BicingDataError` when its data has an unexpected shape. Commit [39e081e](https://github.com/felipeall/bcn-bicing/commit/39e081e).

### Internal

* 📦 Publish to PyPI under the MIT licence. Commit [309bd3b](https://github.com/felipeall/bcn-bicing/commit/309bd3b).
