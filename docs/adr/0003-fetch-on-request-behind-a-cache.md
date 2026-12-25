# Fetch on request behind a cache, without a poller

## Status

Accepted

## Context

The backend needs recent data without putting unnecessary load on Bicing. Most stations report every one to three minutes, so data that is a few seconds old is good enough.

Polling in the background would give steady response times and always leave recent data to serve if Bicing fails. However, it needs a process that never stops, and it calls Bicing even when nobody is using the service. A shared cache such as Redis would keep one copy for all instances, but adds a service to run for little gain at this scale.

## Decision

We will call Bicing only when a request arrives and the cached data has expired. If Bicing fails, we will serve the last good data for a limited time.

## Consequences

- There are no upstream calls when nobody is using the service, and no database or always-on process to run.
- The first request after the cache expires waits for Bicing.
- Serving old data during an outage is best effort, because a new instance may have nothing cached.
- Bicing may get more than one request per cache period, because caches are not shared globally.
