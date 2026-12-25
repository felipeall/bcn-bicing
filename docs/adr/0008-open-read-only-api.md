# Keep the API open, small and identical for everyone

The API is public, with no keys, and any website may call it. The data is already public, a key inside an app could be extracted, and callers cannot make us call Bicing more than the cache allows. It offers the full station list, one station and a health check, without filters or a "nearby" search: the list is about 33 KB compressed, so clients can filter and sort it themselves.

## Consequences

- Every caller gets the same response, so the CDN can share one copy.
- We set the CORS headers ourselves. Starlette's `CORSMiddleware` adds `Vary: Origin`, which would make the CDN keep a copy per website.
- There is no way to identify or block one caller. If abuse appears, add rate limiting in front of the API.
