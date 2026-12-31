# Let the owner turn off the confirmation

## Status

Accepted. Changes [Let an assistant reserve only with confirmation](./0016-let-an-assistant-reserve-only-with-confirmation.md).

## Context

The person had to confirm every reservation, in the assistant's app or on a page. Reserving has worked with the real Bicing, and the owner is the only user. For someone walking to a station, one more step for each try is a nuisance, above all when Bicing refuses and they want to try again.

The server could keep trying by itself after one confirmation. But when to try and when to stop depends on what the person wants, which the assistant knows and the server does not.

## Decision

A setting, `CONFIRM_RESERVATIONS`, decides whether the server asks the person. It is on by default, and off on the owner's server.

When it is off, the tool reserves without asking. Its description tells the assistant to use it only when the person asks, and to try again after a refusal only if they want that. The assistant is responsible for keeping trying, and the server never tries again by itself.

## Consequences

- Reserving takes one message, in any app.
- Nothing on the server stops a wrong reservation. An assistant that misunderstands, or follows instructions hidden in a page, can use up a reservation, which cannot be cancelled and is a strike if unused.
- Some limits remain. The server does not reserve while there is a reservation, and Bicing allows 4 a day and blocks reserving for 15 days after 7 unused ones in a month.
- Before other people use the server, the setting must be on again.
