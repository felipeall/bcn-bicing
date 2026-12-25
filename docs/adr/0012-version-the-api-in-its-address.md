# Version the API in its address

All routes live under `/api/v1`, as in the FastAPI template. A change that would break clients can then ship under `/api/v2` while `/api/v1` keeps working. We did this before the app started using the API, while moving addresses was still free.

## Consequences

- The original `/stations`, `/stations/{id}` and `/health` return 404. There are no redirects, because nothing used them.
- Adding a field is not a breaking change and needs no new version.
- The interactive documentation stays at `/docs`.
