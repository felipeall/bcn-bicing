# Keep a Python SDK and backend in one repository

## Status

Accepted

## Context

Analytics projects want to use Bicing data from Python code, while an app only needs HTTP. Both should see the same station model.

A single package would be simpler, but anyone installing the SDK would also get the web framework. Separate repositories would keep the two apart, but a change to the station model would need two coordinated changes.

## Decision

We build the SDK and the backend in Python, as two packages in one repository. The backend uses the SDK, never the reverse.

## Consequences

- A change to the station model reaches both packages at once.
- Python projects can use the SDK without the backend.
- Projects in other languages must use the API.
