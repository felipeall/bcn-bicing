# Version the API in its address

## Status

Accepted

## Context

Apps depend on the API's addresses and response fields. People update apps at different times, so without versions any breaking change would break the copies already installed.

## Decision

We serve all routes under `/api/v1`. A change that would break clients goes under a new version, such as `/api/v2`, while the old one keeps working. Adding a field is not a breaking change.

## Consequences

- Breaking changes can be released without breaking existing clients.
- During a transition, two versions must be maintained.
