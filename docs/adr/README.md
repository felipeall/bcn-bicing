# Architecture decision records

One file per decision: what we chose, why, and what it costs.

| ADR | Decision |
|---|---|
| [0001](./0001-report-dont-interpret.md) | Report station data without interpreting it |
| [0002](./0002-gbfs-3-as-the-only-source.md) | Use GBFS 3.0 as the only data source |
| [0003](./0003-fetch-on-request-behind-a-cache.md) | Fetch on request behind a cache, without a poller |
| [0004](./0004-live-station-data-only.md) | Provide live station data only |
| [0005](./0005-station-id-is-the-only-identity.md) | Use the station ID as the only identity |
| [0006](./0006-python-sdk-and-backend-in-one-repository.md) | Keep a Python SDK and backend in one repository |
| [0007](./0007-stateless-sync-and-async-clients.md) | Offer stateless sync and async SDK clients |
| [0008](./0008-open-read-only-api.md) | Keep the API open, small and identical for everyone |
| [0009](./0009-host-on-vercel.md) | Host the backend on Vercel's free plan |
| [0010](./0010-follow-the-fastapi-template.md) | Follow the FastAPI full-stack template's layout |
| [0011](./0011-version-the-api-in-its-address.md) | Version the API in its address |

## When to write one

Write an ADR for every technical or business decision that had a real alternative, even if it is easy to reverse: scope, data sources, public behaviour, architecture, technology and hosting.

Keep it to the choice, the reasons and what it costs. Development process, such as commits, reviews, tests and releases, belongs in [Development](../DEVELOPMENT.md). So do code and configuration details, unless they are the decision.

If a decision changes, write a new ADR and note in the old one which ADR replaces it.
