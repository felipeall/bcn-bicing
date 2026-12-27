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

### Account routes

They are off until you set them up:

1. Copy `.env.example` to `.env` in the repository root, and set `BICING_API_KEY`.
2. Start the API and open `/docs`.
3. Click **Authorize** and enter your SMOU email and password. `GET /api/v1/me` now works.

Swagger's example `curl` command contains your password in a form that is easy to decode, so do not share your screen.

## Layout

```
.github/workflows/          Checks that run on every push
CLAUDE.md                   Instructions for coding agents
docs/                       Documentation
sdk/                        SDK, installs as bcn-bicing
├── src/bcn_bicing/
│   ├── client.py           Sync and async clients
│   ├── models.py           Public station model
│   ├── errors.py           Public errors
│   └── _gbfs.py            The only module that knows about GBFS
└── tests/
api/                        Backend, installs as bcn-bicing-api
├── app/
│   ├── main.py             Creates the app; Vercel starts here
│   ├── account.py          Signs in to SMOU, and reuses the sign-in
│   ├── stations.py         Joins the cached feeds into one snapshot
│   ├── nearest.py          Finds the stations closest to a location
│   ├── upstream.py         The only module that talks to SMOU and Bicing's account API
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
