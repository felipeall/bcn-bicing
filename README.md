# bcn-bicing

[![PyPI](https://img.shields.io/pypi/v/bcn-bicing)](https://pypi.org/project/bcn-bicing/)
[![Python](https://img.shields.io/pypi/pyversions/bcn-bicing)](https://pypi.org/project/bcn-bicing/)
[![Checks](https://github.com/felipeall/bcn-bicing/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/felipeall/bcn-bicing/actions/workflows/checks.yml)

Barcelona Bicing from Python or over HTTP: where every station is, how many mechanical and electric bikes it has, and how many docks are free. The Python SDK can also predict availability and use your own Bicing account.

Use it from Python with the **SDK**, or from anything else with the **HTTP API**, which has stations only. Station data needs no account and no key.

An [MCP server](docs/MCP.md) for AI assistants is being built. For now, only its owner can use it.

## Python SDK

```sh
uv add bcn-bicing   # or: pip install bcn-bicing
```

```python
from bcn_bicing import BicingClient, build_stations

with BicingClient() as client:
    feeds = client.gbfs.v3
    stations = build_stations(
        feeds.station_information(), feeds.station_status(), feeds.vehicle_types()
    )

for station in stations:
    print(station.name, station.bikes.mechanical, station.bikes.ebike, station.docks.available)
```

What you need depends on what you want:

| You want | Use | Needs |
|---|---|---|
| Stations | `client.gbfs`, `client.website`, `client.maps` | 🟢 Nothing |
| Predictions | `client.smou` | 🟢 Nothing |
| Your plans, cards, ride totals and SMOU account | `client.smou` | 🟡 SMOU sign-in |
| Your profile and trips, and reserving or unlocking a bike | `client.bicing` | 🔴 SMOU sign-in and Bicing's API key |

```python
with BicingClient(api_key="...") as client:  # the key is only for client.bicing
    client.gbfs.v2.station_information(language="ca")  # needs nothing
    client.sign_in("you@example.com", "your password")
    print(client.smou.ride_stats().total_trips)  # needs the sign-in
    print(client.bicing.profile().can_reserve)  # needs the API key too
```

The SDK does not include Bicing's API key: it belongs to the official app.

It is fully typed, has async clients too, and needs Python 3.12 or later. See the [SDK guide](./sdk/docs/SDK.md).

## HTTP API

Find the five stations closest to Plaça Catalunya:

```sh
curl "https://bcn-bicing-api.vercel.app/api/v1/stations/nearest?lat=41.3870&lon=2.1700"
```

| Route | Returns |
|---|---|
| `/api/v1/stations` | Every station |
| `/api/v1/stations/{station_id}` | One station |
| `/api/v1/stations/nearest?lat=&lon=` | The closest stations, with their distance |

Try it in the [interactive docs](https://bcn-bicing-api.vercel.app/docs), or read the [API guide](./docs/API.md).

## Good to know

- **Data is passed on as Bicing reports it.** A station can show bikes while it is not renting, or stop reporting for hours. Check `is_renting`, `is_returning` and `last_reported` before relying on the counts.
- **No history.** The API has live stations only. The SDK also passes on SMOU's predictions.
- **Account routes are undocumented.** They can break without notice, and using them may break SMOU's terms. Unlocking has not been tested against Bicing.

## Development

```sh
uv sync --all-packages
uv run pytest
```

The SDK is in [`sdk/`](./sdk) and the API in [`api/`](./api). See the [development guide](./docs/DEVELOPMENT.md).

## Licence

[MIT](./LICENSE). This is an independent project, not affiliated with Bicing, its operators or Barcelona City Council.
