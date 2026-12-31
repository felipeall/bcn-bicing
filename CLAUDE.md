# bcn-bicing

Unofficial Barcelona Bicing data: a Python SDK for stations and SMOU accounts (`sdk/`, installs as `bcn-bicing`), an HTTP backend for stations (`api/`, installs as `bcn-bicing-api`), and an MCP server for AI assistants (`mcp/`, installs as `bcn-bicing-mcp`, hosted for its owner only) in one `uv` workspace. The app and analytics projects that use them live in other repositories.

## Workflow

1. **Docs first.** Before writing code, update the document that describes it, mark undecided details **(proposed)**, list them under "To confirm" in `docs/PLAN.md`, and get the user's approval.
   **Record every technical or business decision** as an ADR in `docs/adr/`, in the same commit as the change, including decisions the user makes in conversation. Development process, deployment and code details are not ADRs; `docs/adr/README.md` has the template and what counts.
2. **Code**, with tests that run on saved responses, never the network.
3. **Check.** All four must pass: `uv run pytest`, `uv run mypy`, `uv run ruff check .`, `uv run ruff format --check .`
4. **Sync the docs in the same change.** Done when the build state in `docs/PLAN.md`, `README.md` and the affected document matches the code, confirmed details have lost their **(proposed)** mark, and every line of this file is still true.
5. **Commit** each finished piece of work as you go, on a branch, following [Commits](#commits). Then open a pull request.

## Commits

Conventional Commits 1.0.0: `<type>(<scope>): <description>`, then an optional body and footers, each after a blank line.

- **Types:** `feat` (new behaviour), `fix` (bug), `docs`, `test`, `refactor`, `perf`, `build`, `ci`, `chore`, `revert`. Lowercase.
- **Scopes:** `sdk`, `api` or `mcp`. Leave the scope out when a commit covers none or several.
- **Description:** imperative and specific, such as `feat(sdk): add async client`. Use the body for the reason, when the diff does not show it.
- **Breaking changes:** add `!` before the colon, or a `BREAKING CHANGE:` footer. Renamed and removed SDK or API fields count.
- **One purpose per commit**, with checks passing at each one. Tests and docs for a code change go in the same commit.
- **Merging:** `main` is protected, so changes reach it only through a pull request whose checks pass, by rebase or squash. Merging deploys the API and the MCP server to production. Force pushing works only on other branches; use `--force-with-lease`.

## Versioning

The SDK follows Semantic Versioning 2.0.0. Its public API is every name in the `__all__` of `bcn_bicing` and its providers, including the station's fields.

| Change since the last release | Before 1.0.0 | From 1.0.0 |
|---|---|---|
| Breaking (`!` or `BREAKING CHANGE:`) | Minor | Major |
| `feat(sdk)` | Minor | Minor |
| `fix(sdk)` and other changes users receive | Patch | Patch |

**Every published version gets a GitHub release**, with notes in the style of FastAPI's. Write them in `sdk/docs/RELEASE-NOTES.md` before tagging: the publish workflow turns that section into the release, and stops if it is missing. After tagging, confirm that both PyPI and the GitHub release show the new version. `docs/DEVELOPMENT.md` has the steps and the format.

A released version never changes: fix a bad release with a new one. The API is versioned separately, in its address (`/api/v1`).

## Rules

- **Report, don't interpret.** Return what Bicing reports, including counts that disagree and stations that look dead. Judgements such as "stale" or "usable" belong to clients.
- **Each provider is a package in `sdk/src/bcn_bicing/providers/` with the same layout:** `models/` what comes back, `routes/` addresses, both split by the same topics; `client.py` and `async_client.py` public methods; `inputs.py` what callers pass in and `answers.py` answers we reshape, where needed. Keep models, checks and parsing out of `routes/`. `docs/DEVELOPMENT.md` has the details.
- **Upstream addresses stay in `routes/`.** Each route declares what it `needs`; only `core/credentials.py` hands out credentials.
- **Providers are never merged.** Each keeps its own client and models. Anything that joins or reshapes answers for convenience is an optional function in `helpers/`, which never sends a request. Change `client.py` and `async_client.py` together.
- **Every account method says what it needs:** a sign-in, or a sign-in and the API key. Keep its docstring, `sdk/docs/SDK.md` and `sdk/docs/ROUTES.md` in step. `sdk/docs/SDK.md` also gives the route of every method.
- **Never commit an API key, a session or data from a real account.** Never reserve or unlock for real without the user's approval.
- **The dependency goes one way:** the backend and the MCP server depend on the SDK, and not on each other.
- **An assistant's provider sees everything an MCP tool returns.** Return only the fields listed in `mcp/src/bcn_bicing_mcp/models.py`, and never contact details, card codes, QR codes, sessions or keys.
- **The backend follows the layout of the [FastAPI full-stack template](https://github.com/fastapi/full-stack-fastapi-template/tree/master/backend)**, without its database, migrations, login, email and Docker parts. Put new routes in `api/app/api/routes/`, shared dependencies in `deps.py`, and settings in `core/config.py`.
- **Use the glossary's terms** in code, docs and API fields.

## Where to look

- `docs/PLAN.md`: before starting any work, for scope, next step and open points.
- `docs/GLOSSARY.md`: when naming something. New terms go here, not in a root `GLOSSARY.md`.
- `sdk/docs/DATA-SOURCE.md`: when parsing feeds, adding or removing a station field (update its field mapping), or when upstream data looks wrong; it may be a known quirk.
- `sdk/docs/SDK.md`: when changing models, clients or errors.
- `sdk/docs/ROUTES.md`: before adding an SMOU or Bicing route, for what it needs and its known quirks.
- `docs/MCP.md`: when changing the MCP server's tools, sign-in or hosting.
- `docs/API.md`: when changing routes, responses, caching or hosting.
- `docs/DEVELOPMENT.md`: when changing fixtures or releasing.
- `docs/COMMITS.md`: for a commit case the section above does not cover, such as footer syntax.
- `docs/SEMVER.md`: for a version number the table above does not settle, such as a pre-release or a deprecation.
- `docs/adr/README.md`: the list of decisions. Read it before reversing one or proposing something that may already be settled.
