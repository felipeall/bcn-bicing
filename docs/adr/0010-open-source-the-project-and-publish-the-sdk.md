# Open-source the project and publish the SDK to PyPI

## Status

Accepted

## Context

Other projects need to install the SDK. Installing it from a private repository means that every machine needs access, and without a licence nobody else may legally use the code.

Publishing to PyPI makes the SDK's source public in any case. A private repository would then hide only the backend, the documentation and the history, while leaving users with nowhere to read the docs or report problems. A published version is permanent: it can be withdrawn, but not replaced.

## Decision

We publish the SDK to PyPI as `bcn-bicing`, keep the repository public, and license everything under MIT.

## Consequences

- Anyone can install the SDK with one command, and use or change the code as long as they keep the copyright notice.
- Strangers may depend on the SDK, so breaking changes need care.
- The project is visible, so it must state that it is unofficial and respect the reuse terms of Bicing's live feed.
- The backend's code is public too, so it must never contain secrets.
