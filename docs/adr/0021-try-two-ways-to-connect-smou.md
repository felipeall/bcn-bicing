# Try two ways to connect SMOU

## Status

Superseded by [Connect SMOU on the server's page](./0025-connect-smou-on-the-servers-page.md).

## Context

People have to connect their SMOU account every few days, because refreshing does not extend the sign-in. The [first command](./0020-connect-smou-as-an-mcp-app.md) asks for the password in the terminal. An assistant can run it, but cannot type the password without seeing it, and it needs a computer. Some assistants, such as Muse, only work in the cloud, and can fill in saved passwords on web pages without seeing them.

SMOU has no page where a person can allow another app. It does accept sign-ins from any website, so a page of ours can send the password to SMOU without our server receiving it.

## Decision

Build two ways and compare them in every app we want to support:

- **A page on the hosted server**, which works on any device.
- **The command**, which opens the same page from the person's own computer. An assistant can run it.

In both, the browser sends the password straight to SMOU, and the server receives only the session. We keep what works best.

## Consequences

- An assistant can start connecting, and never needs the password.
- The page's address is the same for everyone. Whoever opens it must sign in, so a link cannot connect one person's SMOU account to somebody else.
- Someone who breaks into the hosted server could change its page to steal passwords as people type them. The command does not have this risk, because its page comes from the person's computer.
- A saved password for SMOU's website is not offered on our page. People must save it again for our address.
- SMOU could stop accepting sign-ins from other websites, which would break both.
