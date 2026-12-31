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
| [0009](./0009-version-the-api-in-its-address.md) | Version the API in its address |
| [0010](./0010-open-source-the-project-and-publish-the-sdk.md) | Open-source the project and publish the SDK to PyPI |
| [0011](./0011-offer-the-nearest-stations.md) | Offer the nearest stations to a location |
| [0012](./0012-cover-smou-accounts-in-the-sdk.md) | Cover SMOU accounts in the SDK |
| [0013](./0013-offer-smou-predictions.md) | Offer SMOU's predictions |
| [0014](./0014-offer-every-provider.md) | Offer every provider, and let the caller choose |
| [0015](./0015-offer-a-hosted-mcp-server-for-one-person.md) | Offer a hosted MCP server for one person |
| [0016](./0016-let-an-assistant-reserve-only-with-confirmation.md) | Let an assistant reserve only with confirmation |
| [0017](./0017-sign-in-to-the-mcp-server-outside-it.md) | Sign in to the MCP server outside it |
| [0018](./0018-open-the-mcp-server-to-anyone.md) | Open the MCP server to anyone |
| [0019](./0019-build-the-mcp-server-with-fastmcp.md) | Build the MCP server with FastMCP |
| [0020](./0020-connect-smou-as-an-mcp-app.md) | Connect SMOU as an MCP app |
| [0021](./0021-try-two-ways-to-connect-smou.md) | Try two ways to connect SMOU |
| [0022](./0022-confirm-on-a-page-when-the-app-cannot-ask.md) | Confirm on a page when the app cannot ask |
| [0023](./0023-tell-the-assistant-what-happened-on-a-page.md) | Tell the assistant what happened on a page |
| [0024](./0024-let-the-owner-turn-off-the-confirmation.md) | Let the owner turn off the confirmation |
| [0025](./0025-connect-smou-on-the-servers-page.md) | Connect SMOU on the server's page |

## When to write one

Write an ADR for every technical or business decision that had a real alternative, even if it is easy to reverse: scope, data sources, public behaviour, architecture and technology.

Use [Michael Nygard's template](https://github.com/architecture-decision-record/architecture-decision-record/tree/main/locales/en-001/templates/decision-record-template-by-michael-nygard), with exactly these sections:

- **Status:** proposed, accepted, rejected, deprecated or superseded.
- **Context:** the problem behind the decision, including the alternatives.
- **Decision:** what we will do.
- **Consequences:** what becomes easier and what becomes harder.

Keep it to technical and business reasoning. Development process, such as commits, reviews, tests and releases, belongs in [Development](../DEVELOPMENT.md). Hosting and deployment belong in [API: Hosting](../API.md#hosting). Code and configuration details stay out too.

If a decision changes, write a new ADR and set the old one's status to "Superseded by" with a link to it.
