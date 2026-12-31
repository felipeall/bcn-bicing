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

## Run the MCP server

```sh
claude mcp add bicing -- uv run --directory "$PWD" bcn-bicing-mcp
```

Run this from the repository root. It adds the server to Claude Code, which then starts it on your computer. `nearest_stations` calls the live Bicing feeds. The account tools have no session yet, so they only say so.

To see the account tools and the confirmation of a reservation, add the demo instead. It never calls Bicing or SMOU: its stations are the eight saved ones, and its account is made up.

```sh
claude mcp add bicing-demo -- uv run --directory "$PWD" python mcp/scripts/demo.py
```

## Layout

```
.github/workflows/          Checks that run on every push
CLAUDE.md                   Instructions for coding agents
docs/                       Documentation for the API, the MCP server and all packages
sdk/                        SDK, installs as bcn-bicing
├── docs/                   Documentation for the SDK
├── src/bcn_bicing/
│   ├── client.py           Both clients: signing in, and a client for each provider
│   ├── session.py          A signed-in account
│   ├── errors.py           Public errors
│   ├── core/               What every provider uses, and knows about none of them
│   │   ├── request.py      One call to a provider, described as data
│   │   ├── credentials.py  What a route needs, and the only code that hands it over
│   │   ├── http.py         Sends requests, sync and async
│   │   ├── answer.py       Reads JSON as the type we expect
│   │   ├── model.py        The base of every provider's models
│   │   ├── types.py        Kinds of value that several models share
│   │   └── client.py       The base of every provider's client
│   ├── helpers/            Optional tools for answers: build_stations, find_nearest and our Station
│   └── providers/          One package per provider, all with the same layout
│       ├── gbfs/           client.gbfs, with v1/, v2/ and v3/
│       ├── website/        client.website
│       ├── maps/           client.maps
│       ├── smou/           client.smou
│       └── bicing/         client.bicing
└── tests/
api/                        Backend, installs as bcn-bicing-api
├── app/
│   ├── main.py             Creates the app; Vercel starts here
│   ├── stations.py         Joins the cached feeds into one snapshot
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
.claude-plugin/              Makes this repository a marketplace for Claude Code
plugins/bicing/             The Claude Code plugin, which adds the hosted MCP server
mcp/                        MCP server, installs as bcn-bicing-mcp
├── main.py                 Where Vercel starts the hosted server
├── scripts/                A demo with a made-up Bicing, and a test of how long a session lasts
├── src/bcn_bicing_mcp/
│   ├── __main__.py         Starts the server on this computer
│   ├── server.py           The tools
│   ├── models.py           What the tools return, and so what an assistant sees
│   ├── reserving.py        The tool that reserves, and its confirmation
│   ├── accounts.py         Uses each person's account, and refreshes its session
│   ├── sessions.py         Where the sessions are kept
│   ├── redis_sessions.py   The same for the hosted server: encrypted, in Redis
│   ├── hosted.py           The hosted server and the addresses its pages use
│   ├── login.py            Who is calling, and whether they may use the server
│   ├── connect.py          The connect and disconnect commands
│   ├── pages.py            The pages for connecting SMOU and confirming a reservation, from page/
│   ├── page_login.py       Signs people in on the hosted pages
│   ├── visits.py           What people did on the pages, for the assistant that waits
│   ├── remembered.py       Remembers people in their browser, for the pages only
│   ├── reservation_page.py Keeps what a person was asked, and reserves once they confirm
│   ├── local_page.py       Shows the same page from this computer, for the command
│   ├── failures.py         Failures, in words for the assistant
│   └── config.py           Settings
└── tests/
```

File names do not say what is public: the `__init__.py` files do. A name is public if the `__init__.py` of `bcn_bicing` or of a provider lists it in `__all__`. Users may rely on those names only, so exporting one is a promise to keep it.

Every provider is a package in `providers/` with the same layout, and each part has one job. A test checks it.

| Part | Its job |
|---|---|
| `models/` | What comes back, in the provider's own shape |
| `routes/` | One function per route: its address, what comes back and what it needs. No models, checks or parsing |
| `client.py` | The public methods of the sync client, which only send a route |
| `async_client.py` | The same methods for asyncio |
| `inputs.py` | What callers can pass in, and the checks on it. Only where there is something to pass |
| `answers.py` | Answers whose shape we change before returning them. Only SMOU has any |

`models/` and `routes/` have one file for each topic, with the same names in both. What the topics share is in `base.py`, such as the address that every route starts with.

| Provider | Topics |
|---|---|
| `gbfs/v1/`, `gbfs/v2/`, `gbfs/v3/` | `stations`, `system` |
| `website/` | `stations` |
| `maps/` | `bicing`, `ambici` |
| `smou/` | `account`, `payments`, `bicing`, `lists`, `legal`, and `sign_in` for routes only |
| `bicing/` | `account`, `trips`, `reservations` |

`gbfs/` itself holds the three versions, and what they share: `models/` and `inputs.py`.

A provider does not import another, with one exception: `smou` uses the key and subscription models of `bicing`, because SMOU passes on Bicing's answers.

The backend and the MCP server depend on the SDK, never the reverse, and not on each other.

## Tests

Tests never use the network. The files in `sdk/tests/fixtures/` are real responses from 25 December 2026, cut down to eight stations. The tests of all three packages use them:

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

The files in `sdk/tests/fixtures/providers/` are real public responses from 29 December 2026, cut down to two items each.

To add a route:

1. Add what it returns to its topic in `models/`, and what it takes, if anything, to `inputs.py`.
2. Add a function to the same topic in `routes/`, and the same method to `client.py` and `async_client.py`, ending its docstring with **Needs:**. Write an ID in an address as a gap, such as `/trips/{trip_id}`: errors then hide it. `{user_id}` is filled in from the session.
3. Add it to the table in `test_providers.py` if it needs nothing, or in `test_account.py` if it does. A test fails if you forget.
4. Add it to [Routes](../sdk/docs/ROUTES.md) and [SDK](../sdk/docs/SDK.md). A test checks that the second has the route of every method.

## Documentation

Write or update the relevant document before the code it describes. Mark anything not yet agreed as **(proposed)**, and list it under [To confirm](./PLAN.md#to-confirm).

## The main branch

A GitHub ruleset, "Protect main", applies to everyone, including the owner:

- Changes need a pull request, but no approval.
- Both `Checks` jobs must pass.
- Only rebase and squash merges are allowed, which keeps the history in a straight line.
- The branch cannot be force pushed or deleted.

The jobs are matched by name, so update the ruleset when renaming one or changing its Python version.

## Deploying the API and the MCP server

Merging a pull request into `main` deploys both to production once the GitHub checks pass. If they fail, the previous versions stay live. Pushing any other branch creates previews, but only the API's works: the MCP server's has no settings.

To deploy the API by hand, run this from the repository root with the [Vercel CLI](https://vercel.com/docs/cli) logged in:

```sh
vercel link --project bcn-bicing-api   # once per checkout
vercel deploy                          # preview
vercel deploy --prod                   # production
```

The MCP server is the project `bcn-bicing-mcp`. Deploy it by merging: a deployment made by hand is not tied to a commit, so it waits for the GitHub checks and does not go online.

The settings are listed in [API: Hosting](./API.md#hosting) and [MCP server: Hosting](./MCP.md#hosting).

## Releasing the SDK

1. Choose the version using the table in [CLAUDE.md](../CLAUDE.md#versioning).
2. Update it with `uv version --package bcn-bicing <version>`, which also updates `uv.lock`.
3. Add a section for the version to [Release notes](../sdk/docs/RELEASE-NOTES.md).
4. Merge it into `main` through a pull request, and wait for the checks on `main` to pass.
5. Tag the newest commit on `main` and push the tag:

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
