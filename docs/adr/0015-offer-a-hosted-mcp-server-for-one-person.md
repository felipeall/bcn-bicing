# Offer a hosted MCP server for one person

## Status

Accepted. The limit to one person is superseded by [ADR 0018](./0018-open-the-mcp-server-to-anyone.md).

## Context

We want to learn how MCP works by letting an AI assistant look up live Bicing stations and use a person's Bicing account. Some assistants already find stations by installing the SDK or reading a public feed, so this is an experiment, not a gap we must fill.

A local server would keep the account on one computer, but would not work from phones or assistants that only accept an address. A hosted one can work from any of them, but is open to the internet and must reach the account.

If anyone could sign in, we would be collecting other people's SMOU passwords and sharing one API key between them, on undocumented routes. SMOU's terms say that a Bicing account is personal and that nobody else may use its data.

The tools could be part of the public API. But that API is open and holds no secrets, and the two would then fail and deploy together.

## Decision

We will offer a hosted MCP server that only its owner can sign in to. It is separate from the public API, and uses the SDK directly. It covers Bicing stations and the owner's Bicing account.

The search by distance becomes an optional SDK helper, shared by the MCP server and the backend.

## Consequences

- The owner can use it from any assistant that supports hosted MCP servers and their sign-in.
- Others who want it must host their own copy.
- We run a public service that can use an account, so its mistakes matter more than the API's.
- Every question calls Bicing, without the backend's cache or its fallback to old data.
- SDK users get the search by distance too, and it becomes part of the public API that we must keep.
