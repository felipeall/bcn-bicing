# Let an assistant reserve only with confirmation

## Status

Accepted. The owner can [turn off the confirmation](./0024-let-the-owner-turn-off-the-confirmation.md).

## Context

Through the [MCP server](./0015-offer-a-hosted-mcp-server-for-one-person.md), an AI assistant can use a person's Bicing account. An assistant can misunderstand, or follow instructions hidden in a page it reads. A reservation cannot be cancelled, and an unused one counts as a strike.

We could offer reading only, which is safest but leaves out what the person asked for. We could rely on the assistant's app to ask before using a tool, but people can turn that off. A "confirmed" parameter would be filled in by the assistant itself.

Unlocking starts a ride that can cost money, and has never been tested against Bicing.

## Decision

The MCP server will read the account and reserve bikes, but not unlock them.

- The server asks the person to confirm each reservation, through the assistant's app. If the app cannot ask, it does not reserve.
- It sends each reservation once. After an error or an unclear answer, it reports the current reservations instead of trying again.
- It does not check first whether the station has enough bikes, but tries anyway. Bicing refuses by itself, a refusal does not count as a strike, and the public count can be minutes old, so a check could turn people away wrongly.
- Tools leave out contact details and card codes, which the assistant does not need.

## Consequences

- An assistant cannot reserve through the server by itself, as long as its app shows the confirmation to the person.
- Reserving does not work in apps without confirmations, or with an older version of MCP.
- The assistant's provider sees the person's trips when the assistant reads them.
- Using account routes from an assistant may break SMOU's terms, as it may from the SDK.
