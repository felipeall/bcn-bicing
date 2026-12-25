# bcn-bicing

Live Barcelona Bicing station data, as a Python SDK and an HTTP backend.

**Unofficial.** This project is not affiliated with Bicing, its operators or Barcelona City Council.

| Package | What it is | State |
|---|---|---|
| [`bcn-bicing`](./sdk) | Typed SDK that reads Bicing's public feeds | Built, not released |
| `bcn-bicing-api` | HTTP backend built on the SDK | Not built |

## Documentation

| Document | Read it for |
|---|---|
| [Plan](./docs/PLAN.md) | Scope, decisions, build order, open points |
| [Glossary](./docs/GLOSSARY.md) | What the terms mean |
| [Data source](./docs/DATA-SOURCE.md) | What Bicing's feeds contain, and their quirks |
| [SDK](./docs/SDK.md) | Station model, clients and errors |
| [API](./docs/API.md) | Routes, responses, caching and hosting |
| [Development](./docs/DEVELOPMENT.md) | Setup, checks, tests and releases |
| [Commit messages](./docs/COMMITS.md) | Commit format, types and scopes |
| [ADR 0001](./docs/adr/0001-report-dont-interpret.md) | Why we report data without interpreting it |
| [ADR 0002](./docs/adr/0002-gbfs-3-as-the-only-source.md) | Why GBFS 3.0 is the only data source |
| [ADR 0003](./docs/adr/0003-fetch-on-request-behind-a-cache.md) | Why the backend fetches on request instead of polling |
