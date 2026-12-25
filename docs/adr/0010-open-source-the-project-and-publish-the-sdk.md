# Open-source the project and publish the SDK to PyPI

## Status

Accepted. Replaces the part of [ADR 0006](./0006-python-sdk-and-backend-in-one-repository.md) about how the SDK is installed.

## Context

Other projects installed the SDK from a Git tag in a private repository, so every machine needed access to it. The code also had no licence, so nobody else could legally use it.

Publishing to PyPI makes the SDK's source public in any case. Keeping the repository private would then hide only the backend, the documentation and the history, while leaving users with nowhere to read the docs or report problems. A published version is permanent: it can be withdrawn, but not replaced.

## Decision

We will publish the SDK to PyPI as `bcn-bicing`, make the repository public, and license everything under MIT.

## Consequences

- Anyone can install the SDK with one command, and use or change the code as long as they keep the copyright notice.
- Strangers may depend on the SDK, so breaking changes need more care.
- The project is more visible, which makes it more important to state that it is unofficial and to confirm the reuse terms of Bicing's live feed.
- The backend's code is public too, so it must never contain secrets.
