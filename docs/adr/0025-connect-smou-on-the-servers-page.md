# Connect SMOU on the server's page

## Status

Accepted. Supersedes [Connect SMOU as an MCP app](./0020-connect-smou-as-an-mcp-app.md) and [Try two ways to connect SMOU](./0021-try-two-ways-to-connect-smou.md).

## Context

We built two ways to connect a SMOU account: a page on the hosted server, and a command that showed the same page from the person's own computer. The owner tried both and they felt the same. The page also works on a phone, needs no installation and remembers the person for 30 days. The command needed a computer, and was never published.

The command's advantage was trust: its page came from code that the person could read, and not from our server.

## Decision

Keep the page, and remove the command. The server accepts a session only from its own page, and no longer from any app that the person signed in to.

## Consequences

- There is one way to connect, and less code to look after.
- An assistant cannot connect or disconnect an account, not even with its own valid token.
- Someone who breaks into the server could change the page to steal passwords as people type them. People have to trust the server. If that keeps people away once it is open to anyone, the command is in the git history.
- A saved password for SMOU's website is not offered on our page. People must save it again for our address.
- SMOU could stop accepting sign-ins from other websites, which would break the page.
