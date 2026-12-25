# bcn-bicing

Unofficial typed SDK for Barcelona Bicing station data. Not affiliated with Bicing or its operators.

```python
from bcn_bicing import BicingClient

with BicingClient() as client:
    for station in client.get_stations():
        print(station.name, station.bikes.available)
```
