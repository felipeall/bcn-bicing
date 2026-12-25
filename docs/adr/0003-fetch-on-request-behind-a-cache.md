# Fetch on request behind a cache, without a poller

The backend calls Bicing only when a request arrives and its cached data has expired. We chose this over polling in the background because it makes no calls when nobody is using the service, and it runs on free hosting that shuts down when idle, with no database or always-on machine.

## Considered options

- **Background poller with an in-memory snapshot:** gives steady response times and always has recent data to serve if Bicing fails, but needs a process that never stops.
- **Shared cache such as Redis:** would keep one copy for all instances, but adds a service to run for little gain at this scale.

## Consequences

- The first request after the cache expires waits for Bicing.
- Serving old data during an outage is best effort, because a new instance or CDN region may have nothing cached.
- Bicing may get more than one request per cache period, because caches are not shared globally.
- Collecting history here would need a different design. History is out of scope.
