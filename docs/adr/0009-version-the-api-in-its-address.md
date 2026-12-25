# Version the API in its address

## Status

Accepted

## Context

The app will depend on the API's addresses and response fields. Without versions, any breaking change would break the app the moment it is released.

The first release had no version in its addresses, but nothing was using it yet, so moving was still free.

## Decision

We will serve all routes under `/api/v1`. A change that would break clients goes under a new version, such as `/api/v2`, while the old one keeps working. Adding a field is not a breaking change.

## Consequences

- Breaking changes can be released without breaking existing clients.
- During a transition, two versions must be maintained.
- The original addresses return 404, with no redirects.
