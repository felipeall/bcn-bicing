# Host the backend on Vercel's free plan

The backend runs as a Vercel function in Paris, behind Vercel's CDN. It costs nothing, can shut down when idle, and the CDN does most of the caching that [ADR 0003](./0003-fetch-on-request-behind-a-cache.md) relies on.

## Considered options

- **Fly.io:** its free plan covers a small always-on machine, but needs a card and bills the whole month's usage once it passes $5. An always-on machine is also more than we need.

## Consequences

- In-memory data lasts only as long as an instance, and is not shared between instances.
- Root Directory, region and Deployment Checks are Vercel project settings, not files here. They are listed in [API: Hosting](../API.md#hosting).
- Vercel only deploys commits whose author it can match to the account owner.
- The free plan's terms must be checked if the app ever makes money.
