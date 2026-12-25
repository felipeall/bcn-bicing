# Keep a Python SDK and backend in one repository

## Status

Accepted. How the SDK is installed is superseded by [ADR 0010](./0010-open-source-the-project-and-publish-the-sdk.md).

## Context

Analytics projects want to use Bicing data from Python code, while the app only needs HTTP. Both should see the same station model.

A single package would be simpler, but anyone installing the SDK would also get the web framework. Publishing the SDK to PyPI would make it easier to install, but is a public commitment nobody needs yet.

## Decision

We will build the SDK and the backend in Python, as two packages in one repository. The backend uses the SDK. Other projects install the SDK from a Git tag.

## Consequences

- A change to the station model reaches both packages at once.
- Python projects can use the SDK without the backend.
- The SDK can never depend on the backend.
- Installing the SDK needs access to this private repository.
- Projects in other languages must use the API.
