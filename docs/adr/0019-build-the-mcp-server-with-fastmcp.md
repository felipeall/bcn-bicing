# Build the MCP server with FastMCP

## Status

Accepted.

## Context

The [MCP server](./0015-offer-a-hosted-mcp-server-for-one-person.md) began with the official `mcp` package. It could also be built with FastMCP, a separate project on top of that package, either as its own server or inside our API, where FastAPI now offers it directly.

FastMCP comes with a login for WorkOS AuthKit, which we would otherwise write and look after ourselves. The official package lets one piece of code ask for a confirmation in both older and newer versions of MCP. FastMCP needs a different one for each.

Inside the API there would be one project and one address, but the public API would also hold people's sessions and Bicing's API key.

## Decision

We will use FastMCP, in a server separate from the API.

Reserving supports only the version of MCP from 28 July 2026 onwards. Older versions cannot show a confirmation on a hosted server anyway.

## Consequences

- We write less of the code that decides who gets in.
- We depend on a second project, which follows the official package's changes in its own time.
- An app with an older version of MCP cannot reserve, even with the server on the same computer. The other tools still work.
- FastMCP accepts any answer to a confirmation, so we check ourselves that it belongs to the person and to the question they were shown.
