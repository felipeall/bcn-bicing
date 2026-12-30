# Offer every provider, and let the caller choose

## Status

Accepted. Supersedes [ADR 0002](./0002-gbfs-3-as-the-only-source.md) for the SDK, and replaces the separate account clients of [ADR 0012](./0012-cover-smou-accounts-in-the-sdk.md).

## Context

The same information about Bicing is available from several places: three versions of GBFS, Bicing's website, the maps in the SMOU app, and SMOU's and Bicing's account routes. They differ. GBFS 2.3 has altitude, 3.0 has every language at once, and SMOU returns keys and plans without the API key that Bicing asks for.

So far the SDK chose for the caller. Someone who wanted another provider had to work out its routes alone.

We considered one client per domain. But one sign-in works for both SMOU and Bicing, so callers would have to pass a session between clients. We also considered merging the providers into one model, which would hide where a value came from and force us to decide which provider is right.

## Decision

The SDK will offer every route we know that returns data, from every provider and version, and the caller will choose.

- One client, sync or async, has a client inside it for each provider: `gbfs.v3`, `gbfs.v2`, `gbfs.v1`, `website`, `maps`, `smou` and `bicing`.
- Each provider keeps its own shape and models. Nothing is merged, and no provider stands in for another.
- The caller signs in once, on the client. Each route declares what it needs, and only that is sent: the API key only to Bicing's account routes, and nothing to public ones.
- The client only returns what providers send. Our own station model, which joins three GBFS 3.0 feeds, becomes an optional helper that works on their answers. It replaces `get_stations()`.
- The HTTP API uses that helper, so it still reads GBFS 3.0 only.
- Routes that were always empty return plain data, because we cannot know their fields.

## Consequences

- Callers can compare providers, or change to another when one fails.
- A client now holds both public and account routes, so keeping credentials away from public providers depends on our code, not on separate clients.
- There are many more routes to maintain, and most are undocumented.
- Getting complete stations takes three calls and the helper, instead of one method.
- The helper takes the full feeds, so an unexpected change in a field it does not use can still stop it.
- Callers must learn that the same thing can have different names and types in each provider.
