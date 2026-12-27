# bcn-bicing

[![PyPI](https://img.shields.io/pypi/v/bcn-bicing)](https://pypi.org/project/bcn-bicing/)
[![Python](https://img.shields.io/pypi/pyversions/bcn-bicing)](https://pypi.org/project/bcn-bicing/)
[![Checks](https://github.com/felipeall/bcn-bicing/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/felipeall/bcn-bicing/actions/workflows/checks.yml)

Live Barcelona Bicing station data: where every station is, how many mechanical and electric bikes it has, and how many docks are free.

Use it from Python with the **SDK**, or from anything else with the **HTTP API**. Neither needs a key.

## Python SDK

```sh
uv add bcn-bicing   # or: pip install bcn-bicing
```

```python
from bcn_bicing import BicingClient

with BicingClient() as client:
    for station in client.get_stations():
        print(station.name, station.bikes.mechanical, station.bikes.ebike, station.docks.available)
```

It is fully typed, has an async client too, and needs Python 3.12 or later. See the [SDK guide](./docs/SDK.md).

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
- **Only live data.** There is no history and there are no forecasts.

## Development

```sh
uv sync --all-packages
uv run pytest
```

The SDK is in [`sdk/`](./sdk) and the API in [`api/`](./api). See the [development guide](./docs/DEVELOPMENT.md).

The API can also sign in to SMOU accounts. These account routes are off by default, need an API key to run, and use undocumented endpoints that may break SMOU's terms. See [Account routes](./docs/API.md#account-routes).

## Licence

[MIT](./LICENSE). This is an independent project, not affiliated with Bicing, its operators or Barcelona City Council.
