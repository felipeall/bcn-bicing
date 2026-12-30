# Open the MCP server to anyone

## Status

Accepted. Replaces the limit to one person in [ADR 0015](./0015-offer-a-hosted-mcp-server-for-one-person.md), and how SMOU is connected in [ADR 0017](./0017-sign-in-to-the-mcp-server-outside-it.md).

## Context

The server is built for its owner, who also wants to let anyone try it with their own account. Other choices were to share only the station search, to invite a few people, or to let others host their own copy. They are safer, but leave out the account tools or need much more setup.

Opening it means keeping sessions that can use strangers' accounts. SMOU's terms say that an account is personal and that nobody else may use its data, and they do not mention tools like this one.

With several people, the server must know which login belongs to which SMOU account. Bicing's account routes also need the official app's API key. Each person could bring their own, which would keep us from using it on behalf of strangers, but few would have one. One key on the server gives everyone every tool.

## Decision

Anyone may sign up and connect their own SMOU account. The owner uses it alone first, and sign-up opens last.

- The server is built for many people from the start. One setting lists who may use it, and opening it means changing that setting, not the code.
- Everything is kept per person. A person's login only ever reaches their own session.
- People connect with a command on their own computer. It signs them in to the server through the browser, and to SMOU directly, then gives the server the session.
- The owner's API key on the server is used for everyone.
- A session is deleted when the person disconnects, or after 30 days without use.
- Before signing up, people can read that this is unofficial, what is stored, and what can go wrong.
- The owner can close sign-up, or turn off every account tool, at once.

## Consequences

- Anyone can use their account from an assistant without hosting anything.
- A leak of the database together with the encryption key would expose everyone who connected.
- We handle other people's personal data, so privacy law may apply to us. This must be checked before sign-up opens.
- SMOU or Bicing may object to a public service sooner than to one person's tool, and could block it.
- Every account call, by anyone, uses the owner's API key. If Bicing blocks it, the account tools stop for everyone, the owner included.
- The command must be published, because people need it on their own computers.
