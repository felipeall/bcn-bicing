# Release notes

What changed in each published version of the SDK. The newest version comes first, and each section becomes the GitHub release for that version. [Development](./DEVELOPMENT.md#release-notes) describes the format.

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
