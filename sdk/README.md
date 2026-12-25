# bcn-bicing

Live Barcelona Bicing station data for Python, with types and both sync and async clients.

**Unofficial.** Not affiliated with Bicing, its operators or Barcelona City Council.

```sh
uv add bcn-bicing   # or: pip install bcn-bicing
```

```python
from bcn_bicing import BicingClient

with BicingClient() as client:
    for station in client.get_stations():
        print(station.name, station.bikes.mechanical, station.bikes.ebike)
```

Each call fetches from Bicing's public feeds, so avoid calling it more often than you need. Stations are returned as Bicing reports them: check `is_renting`, `is_returning` and `last_reported` before relying on the counts.

See the [documentation](https://github.com/felipeall/bcn-bicing/blob/main/docs/SDK.md) for the async client, every field and the errors.
