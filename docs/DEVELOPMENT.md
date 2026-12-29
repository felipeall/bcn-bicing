# Development

You need [uv](https://docs.astral.sh/uv/) and Python 3.12 or later.

## Setup

```sh
uv sync --all-packages
```

## Checks

```sh
uv run pytest
uv run mypy
uv run ruff check .
uv run ruff format --check .
```

GitHub Actions runs the same checks on every push, with Python 3.12 (which Vercel uses) and 3.15. The API only goes live once both jobs pass.

## Run the API

```sh
uv run uvicorn app.main:app --reload
```

This calls the live Bicing feeds. Interactive documentation is at http://127.0.0.1:8000/docs.

## Layout

```
.github/workflows/          Checks that run on every push
CLAUDE.md                   Instructions for coding agents
docs/                       Documentation
sdk/                        SDK, installs as bcn-bicing
├── src/bcn_bicing/
│   ├── client.py           Station clients, sync and async: no sign-in
│   ├── account_client.py   Account clients, sync and async: sign-in
│   ├── models.py           Public station and prediction models
│   ├── account.py          Public account models
│   ├── errors.py           Public errors
│   ├── _http.py            Sends requests and turns failures into our errors
│   ├── _gbfs.py            The only module that knows about GBFS
│   ├── _smou.py            Every SMOU route: sign-in and predictions too
│   └── _pbsc.py            Bicing's account routes, which need the API key
└── tests/
api/                        Backend, installs as bcn-bicing-api
├── app/
│   ├── main.py             Creates the app; Vercel starts here
│   ├── stations.py         Joins the cached feeds into one snapshot
│   ├── nearest.py          Finds the stations closest to a location
│   ├── models.py           Response bodies
│   ├── api/
│   │   ├── main.py         Collects the routers
│   │   ├── deps.py         Dependencies shared by routes
│   │   └── routes/         One file per group of routes
│   └── core/
│       ├── config.py       Settings
│       ├── cache.py        In-memory cache, one per feed
│       └── http.py         Cache and CORS headers
└── tests/                  Mirrors app/
```

The backend depends on the SDK, never the reverse.

## Tests

Tests never use the network. The files in `sdk/tests/fixtures/` are real responses from 25 December 2026, cut down to eight stations. Both packages' tests use them:

| Station | Why it is there |
|---|---|
| 1 | Ordinary station |
| 55, 107 | Bike-type counts do not add up to the total |
| 56 | Not installed |
| 246 | Shows available docks but refuses returns |
| 537 | City station number differs from the station ID |
| 548 | No post code |
| 572 | Renting, but last reported 35 hours earlier |

Account tests use made-up data written in the test itself. **Never save an answer from a real account**, even with names removed.

To add a route, describe it once as a `Request` in `_smou.py` or `_pbsc.py`, and add one method to each client that says what it needs. Then add it to [Routes](./ROUTES.md) and to the table in `test_account.py`.

## Documentation

Write or update the relevant document before the code it describes. Mark anything not yet agreed as **(proposed)**, and list it under [To confirm](./PLAN.md#to-confirm).

## Deploying the API

Pushing to `main` deploys to production once the GitHub checks pass. If they fail, the previous version stays live. Pushing any other branch creates a preview.

To deploy by hand, run this from the repository root with the [Vercel CLI](https://vercel.com/docs/cli) logged in:

```sh
vercel link --project bcn-bicing-api   # once per checkout
vercel deploy                          # preview
vercel deploy --prod                   # production
```

The project's settings are listed in [API: Hosting](./API.md#hosting).

## Releasing the SDK

1. Choose the version using the table in [CLAUDE.md](../CLAUDE.md#versioning).
2. Update it with `uv version --package bcn-bicing <version>`, which also updates `uv.lock`.
3. Add a section for the version to [Release notes](./RELEASE-NOTES.md).
4. Commit and push to `main`, and wait for the checks to pass.
5. Tag that commit and push the tag:

   ```sh
   git tag -a v<version> -m "bcn-bicing <version>"
   git push origin v<version>
   ```

The tag starts `.github/workflows/publish.yml`, which runs the checks again, confirms that the tag matches the package version and has release notes, publishes to PyPI, and creates the GitHub release. No token is stored: PyPI trusts that workflow in this repository, through the `pypi` environment.

A version cannot be published twice. If a release is bad, yank it on PyPI and publish a new one.

### Release notes

They follow the style of [FastAPI's releases](https://github.com/fastapi/fastapi/releases):

- Start with a short introduction when there is something worth explaining, such as a new feature, how to upgrade, or a measured improvement. Small releases do not need one.
- Group changes under these headings, in this order, leaving out empty ones: Breaking Changes, Features, Fixes, Refactors, Upgrades, Docs, Internal.
- Write one bullet per change: an emoji, what changed for the user, and a link to the commit or pull request.
- Include only changes to the SDK, not to the API.

| Heading | Emoji |
|---|---|
| Breaking Changes | 💥 |
| Features | ✨ |
| Fixes | 🐛 |
| Refactors | ♻️, or ⚡️ for speed |
| Upgrades | ⬆️ |
| Docs | 📝 |
| Internal | 👷 for CI, ✅ for tests, 📦 for packaging, 🔧 for the rest |
