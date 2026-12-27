# Architecture decision records

One file per decision: what we chose, why, and what it costs. Together they describe the project as it is now.

| ADR | Decision |
|---|---|
| [0001](./0001-report-dont-interpret.md) | Report station data without interpreting it |
| [0002](./0002-gbfs-3-as-the-only-source.md) | Use GBFS 3.0 as the only source of station data |
| [0003](./0003-fetch-on-request-behind-a-cache.md) | Fetch on request behind a cache, without a poller |
| [0004](./0004-live-data-only.md) | Provide live data only |
| [0005](./0005-station-id-is-the-only-identity.md) | Use the station ID as the only identity |
| [0006](./0006-python-sdk-and-backend-in-one-repository.md) | Keep a Python SDK and backend in one repository |
| [0007](./0007-stateless-sync-and-async-clients.md) | Offer stateless sync and async SDK clients |
| [0008](./0008-open-station-data.md) | Keep station data open to everyone |
| [0009](./0009-version-the-api-in-its-address.md) | Version the API in its address |
| [0010](./0010-open-source-the-project-and-publish-the-sdk.md) | Open-source the project and publish the SDK to PyPI |
| [0011](./0011-offer-the-nearest-stations.md) | Offer the nearest stations to a location |
| [0012](./0012-offer-account-routes.md) | Offer account routes to SMOU users |

## When to write one

Write an ADR for every technical or business decision that had a real alternative, even if it is easy to reverse: scope, data sources, public behaviour, architecture and technology.

Use [Michael Nygard's template](https://github.com/architecture-decision-record/architecture-decision-record/tree/main/locales/en-001/templates/decision-record-template-by-michael-nygard), with exactly these sections:

- **Status:** proposed or accepted.
- **Context:** the problem behind the decision, including the alternatives.
- **Decision:** what we do.
- **Consequences:** what becomes easier and what becomes harder.

Keep it to technical and business reasoning. Development process, such as commits, reviews, tests and releases, belongs in [Development](../DEVELOPMENT.md). Hosting and deployment belong in [API: Hosting](../API.md#hosting). Code and configuration details stay out too.

## Keeping them current

Every ADR describes the current decision, as if it had always been so. When a decision changes:

- **Rewrite the ADRs it affects**, so that none contradicts another. Do not write "superseded by" or "replaces".
- **Delete an ADR** that no longer applies, and do not reuse its number.
- **Leave out the story:** what we used to do, when it changed, and counts that will go out of date. Git keeps the history.
