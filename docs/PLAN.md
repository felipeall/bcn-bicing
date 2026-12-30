# Plan

**Status:** agreed on 25 December 2026, extended to every provider, SMOU accounts and predictions on 29 December, and to an MCP server on 30 December. The API is live, and version 1.0.0 of the SDK is on PyPI.

Items marked **(proposed)** in any document have not been confirmed yet. They are listed in [To confirm](#to-confirm).

## Goal

Build three Python packages in this repository:

1. **`bcn-bicing`**: a typed SDK for every known provider of Bicing data, and a person's own SMOU and Bicing account. See [SDK](../sdk/docs/SDK.md).
2. **`bcn-bicing-api`**: an HTTP backend that uses the SDK to serve the station data. See [API](./API.md).
3. **`bcn-bicing-mcp`**: a hosted server that lets an AI assistant use the stations and a person's own account. It is for its owner first, and then for anyone. See [MCP server](./MCP.md).

Their consumers live in other repositories: an app, and possibly analytics projects. The app calls the backend. Python projects can use the SDK directly.

### Out of scope

- History, storage and analytics. Open Data BCN already publishes monthly archives with 5-minute snapshots.
- Forecasts of our own: the SDK only passes on SMOU's
- Scanning for stations that are missing from the main feed
- Merging providers, or falling back from one to another. The caller chooses
- Accounts and predictions in the HTTP API
- Account changes whose request shape is unknown, such as buying a plan. See [Routes](../sdk/docs/ROUTES.md#actions-we-have-not-tried)
- Other bike systems, and any user interface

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
| 6 | SDK 1.0.0: every provider, SMOU accounts and predictions | Done |
| 7 | Hosted MCP server for stations and accounts. See [MCP server](./MCP.md) | In progress |

**Done when:**

- `/api/v1/stations` returns every listed station, with counts matching the feed.
- Repeated requests within 30 seconds cause no further upstream calls from the same instance.
- With upstream blocked, a warm instance serves its last data with the original `fetched_at`. After 1 hour, or with an empty cache, it returns 503.
- Tests run without network access.
- Another project can install the SDK from PyPI.
- Every SDK method says whether it needs nothing, a sign-in, or a sign-in and the API key, and every read has worked with a real account.

## To confirm

Nothing at the moment.

## To verify

- Which way of connecting SMOU to keep, the server's page or the command. See [the comparison](./MCP.md#comparing-the-two-ways-to-connect).
- How many days SMOU lets a session be refreshed after a new sign-in. The end is fixed and refreshing does not move it, so it decides how often people must connect to the MCP server again.
- `unlock` against the real Bicing, and a refused reservation. They have only run against made-up answers.
- An open trip on a real account, and whether `bicing.open_trips` lists one that began in the previous month.
- Whether signing in works for accounts with two-step verification.
- Whether SMOU's terms allow using its account routes.
- Vercel's Hobby plan allows the app's use, particularly if it ever makes money.
- The reuse terms for the live GBFS feed. The CC BY 4.0 licence is confirmed only for Open Data BCN.

## Risks

| Risk | Response |
|---|---|
| Bicing blocks or limits us | Two cache layers, and a pause after errors |
| Fields outside the GBFS standard, such as `cross_street`, disappear | Optional in the model |
| A reservation is made twice, or without anyone noticing | Actions are never retried, and `accepted` tells a refusal from an answer we do not know |
| SMOU or Bicing changes an undocumented route | Pydantic checks every answer. A missing required field fails clearly, but a renamed optional one only becomes `None` |
| Heavy or abusive traffic | Caching first; add rate limiting if it happens |
| The service looks official | State clearly that it is unofficial |
