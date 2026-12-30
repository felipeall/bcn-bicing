# Sign in to the MCP server outside it

## Status

Accepted. How SMOU is connected is superseded by [ADR 0018](./0018-open-the-mcp-server-to-anyone.md).

## Context

The [MCP server](./0015-offer-a-hosted-mcp-server-for-one-person.md) needs two things: to know that its owner is calling, and a SMOU session to use the account.

Many MCP servers get both in one step, because the service behind them has a page where a person allows another app. We found none for SMOU: no developer documentation, and a website that sends the email and password directly. Bicing's own routes accept only a SMOU session, with the API key.

The server could show its own page for the SMOU password, and give the encrypted session to the assistant's app. That needs no database. But a public page would accept SMOU passwords, the password would pass through the server, and we would write a login system ourselves.

For the login service we compared WorkOS AuthKit, Clerk and Auth0. All support the way MCP apps register themselves. WorkOS documents MCP servers in most detail, including tokens tied to one server, and is free at this size.

## Decision

We will keep both sign-ins outside the server.

- WorkOS AuthKit proves who is calling. Only the owner is accepted.
- The owner connects SMOU with a command on their own computer, which stores the encrypted session in a small database. The server refreshes it.

## Consequences

- The SMOU password never reaches the server, and no public page asks for it.
- We write much less security code.
- The server depends on a login service and a database, besides Vercel.
- The session is stored. Whoever gets both the database and the encryption key can use the account until the session ends.
- When SMOU stops accepting the session, the owner needs their computer to connect again. That is at least every few days, because refreshing does not extend the sign-in.
