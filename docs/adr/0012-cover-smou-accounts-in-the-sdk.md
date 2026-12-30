# Cover SMOU accounts in the SDK

## Status

Accepted, except for the separate account clients, which [ADR 0014](./0014-offer-every-provider.md) replaced with one client that covers every provider. Extends [ADR 0002](./0002-gbfs-3-as-the-only-source.md) and [ADR 0007](./0007-stateless-sync-and-async-clients.md) to accounts, and replaces the limit to station data in [ADR 0004](./0004-live-station-data-only.md).

## Context

People rent Bicing bikes with a SMOU account. Their trips, plans, reservations and unlocks are only available from undocumented routes of SMOU and Bicing, which every project would otherwise have to work out again.

We could have replaced GBFS with SMOU's station list too. That list repeats GBFS without being a standard, and changing would break current users for no gain.

Signing in could live in the existing client, or in one of its own. Bicing's account routes also need the official app's API key, which is not ours to publish.

## Decision

The SDK will cover the SMOU and Bicing account routes that concern Bicing or the person's SMOU account, including reserving and unlocking. Pydantic checks what we send and what comes back.

- Stations still come from GBFS.
- Accounts have their own sync and async clients, so the station client never handles a password, token or key.
- We sign in as SMOU's website, whose client secret is public in its JavaScript. The iPhone app's sign-in needs a code sent to the person.
- The caller supplies the API key. Without it, only the methods that need it fail, before anything is sent.
- The client keeps the session, but not the password. It never signs in again, refreshes or retries on its own.
- An incomplete answer (HTTP 206) is an error, because SMOU sends an empty list with it.

## Consequences

- Python projects can use a Bicing account through typed methods.
- These routes can change without notice, and using them may break SMOU's terms.
- A reservation cannot be sent twice by accident, but after any error the caller must find out whether it was made.
- Callers must keep sessions safe and refresh them.
- Models were built from one account, so most account fields are optional.
- Unlocking is untested against Bicing.
