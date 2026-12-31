# Connect SMOU as an MCP app

## Status

Superseded by [Connect SMOU on the server's page](./0025-connect-smou-on-the-servers-page.md).

## Context

The command that [connects a SMOU account](./0018-open-the-mcp-server-to-anyone.md) must first prove to the server who is running it. WorkOS offers a login made for command-line tools, and apps that are registered once by hand. By default, the tokens from hand-registered apps do not say which server they are for. Accepting them would mean a weaker check exactly where people hand over a SMOU session.

## Decision

The command signs in the way an assistant's app does: it registers itself with the login service, opens the browser, and gets a token for this server only. The server has one check for everyone.

## Consequences

- A token meant for something else can never be used to connect or disconnect an account.
- The login service must let apps register themselves, which some assistants need too.
- Every time someone connects, the login service lists another app. The list may need tidying.
