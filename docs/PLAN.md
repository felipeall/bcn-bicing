# Plan

**Status:** agreed on 25 December 2026. Steps 1 and 2 of the build order are done.

Items marked **(proposed)** in any document have not been confirmed yet. They are listed in [To confirm](#to-confirm).

## Goal

Build two Python packages in this repository:

1. **`bcn-bicing`**: a typed SDK that reads Bicing's public feeds and returns clean station objects. See [SDK](./SDK.md).
2. **`bcn-bicing-api`**: an HTTP backend that uses the SDK to serve the same data. See [API](./API.md).

Their consumers live in other repositories: an app, and possibly analytics projects. The app calls the backend. Python projects can use the SDK directly.

### Out of scope

- History, storage and analytics. Open Data BCN already publishes monthly archives with 5-minute snapshots.
- Forecasts
- Scanning for stations that are missing from the main feed
- A fallback data source
- Smou login, user profiles, trip history, and reserving or unlocking bikes
- Other bike systems, and any user interface

## Decisions

- **Report, don't interpret.** See [ADR 0001](./adr/0001-report-dont-interpret.md).
- **GBFS 3.0 is the only source.** See [ADR 0002](./adr/0002-gbfs-3-as-the-only-source.md).
- **The station ID is the only identity.** The city station number is an attribute and never works as an ID in routes.
- **All listed stations are returned**, including uninstalled ones.
- **GBFS details stay inside one SDK module**, so a change of version does not reach consumers.
- **The backend calls Bicing only on request, behind a cache.** There is no poller. See [ADR 0003](./adr/0003-fetch-on-request-behind-a-cache.md).
- **Python only**, in one `uv` workspace. The SDK never depends on the backend.
- **The SDK is installed from a Git tag**, not PyPI, for now.

## Build order

| Step | Work | State |
|---|---|---|
| 1 | Workspace, station model and GBFS 3.0 parsing | Done |
| 2 | Sync and async clients | Done |
| 3 | Backend routes and caching | Next |
| 4 | Deployment to Vercel | |

Test a minimal Vercel deployment at the start of step 3, because a problem there could change the repository layout.

**Done when:**

- `/stations` returns every listed station, with counts matching the feed.
- Repeated requests within 30 seconds cause no further upstream calls from the same instance.
- With upstream blocked, a warm instance serves its last data with the original `fetched_at`. After 1 hour, or with an empty cache, it returns 503.
- Tests run without network access.
- Another repository can install the SDK from a Git tag.

## To confirm

1. **API response shapes** in [API](./API.md).
2. **CORS:** allow requests from any website? Recommended: yes, since the data is public. It only matters if the app runs in a browser.
3. **Retry pause:** wait 10 seconds after a failed call to Bicing before trying again.

## To verify

- Vercel can deploy the backend from a `uv` workspace where it depends on a sibling package.
- Vercel's Hobby plan allows the app's use, particularly if it ever makes money.
- The reuse terms for the live GBFS feed. The CC BY 4.0 licence is confirmed only for Open Data BCN.

## Risks

| Risk | Response |
|---|---|
| Bicing blocks or limits us | Two cache layers, and a pause after errors |
| Fields outside the GBFS standard, such as `cross_street`, disappear | Optional in the model |
| Heavy or abusive traffic | Caching first; add rate limiting if it happens |
| The service looks official | State clearly that it is unofficial |
