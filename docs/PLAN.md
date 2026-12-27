# Plan

**Status:** agreed on 25 December 2026. Steps 1 to 5 are complete: the API is live and the SDK is on PyPI.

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
- Other bike systems, and any user interface

SMOU sign-in and account actions are out of scope for the SDK. The API offers them, but they are off by default. See [API: Account routes](./API.md#account-routes).

## Decisions

Each decision, with its reasons, is in the [architecture decision records](./adr/README.md).

## Build order

| Step | Work | State |
|---|---|---|
| 1 | Workspace, station model and GBFS 3.0 parsing | Done |
| 2 | Sync and async clients | Done |
| 3 | Backend routes and caching | Done |
| 4 | Deployment to Vercel | Done |
| 5 | SDK on PyPI | Done |
| 6 | Account routes in the API | Done |
| 7 | Reservations, which only preview unless `confirm` is true | Not started |

**Done when:**

- `/api/v1/stations` returns every listed station, with counts matching the feed.
- Repeated requests within 30 seconds cause no further upstream calls from the same instance.
- With upstream blocked, a warm instance serves its last data with the original `fetched_at`. After 1 hour, or with an empty cache, it returns 503.
- Tests run without network access.
- Another project can install the SDK from PyPI.

## To confirm

Nothing at the moment.

## To verify

- Vercel's Hobby plan allows the app's use, particularly if it ever makes money.
- The reuse terms for the live GBFS feed. The CC BY 4.0 licence is confirmed only for Open Data BCN.
- Whether Bicing accepts a website sign-in for reservations.

## Risks

| Risk | Response |
|---|---|
| Bicing blocks or limits us | Two cache layers, and a pause after errors |
| Fields outside the GBFS standard, such as `cross_street`, disappear | Optional in the model |
| Heavy or abusive traffic | Caching first; add rate limiting if it happens |
| Strangers use the account routes to try passwords at SMOU | Account routes are off by default; add rate limiting before turning them on in production |
| The service looks official | State clearly that it is unofficial |
