# bcn-bicing

Barcelona Bicing for Python: live stations, predictions and your own account, with types and both sync and async clients.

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

| You want | Client | Needs |
|---|---|---|
| Stations and predictions | `BicingClient` | 🟢 Nothing |
| Your plans, cards, ride totals and SMOU account | `BicingAccountClient` | 🟡 SMOU sign-in |
| Your profile and trips, and reserving or unlocking a bike | `BicingAccountClient` | 🔴 SMOU sign-in and Bicing's API key |

```python
from bcn_bicing import BicingAccountClient

with BicingAccountClient(api_key="...") as client:
    client.sign_in("you@example.com", "your password")
    print(client.get_ride_stats().total_trips)  # needs the sign-in
    print(client.get_profile().can_reserve)  # needs the API key too
```

Accounts and predictions need version 0.2.0 or later. The SDK does not include Bicing's API key: it belongs to the official app. Account routes are undocumented, so they can break without notice, and using them may break SMOU's terms.

Each call fetches from Bicing or SMOU, so avoid calling it more often than you need. Stations are returned as Bicing reports them: check `is_renting`, `is_returning` and `last_reported` before relying on the counts.

See the [documentation](https://github.com/felipeall/bcn-bicing/blob/main/docs/SDK.md) for signing in, the async clients, every field and the errors.
