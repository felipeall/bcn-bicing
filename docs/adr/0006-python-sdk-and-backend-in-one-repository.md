# Keep a Python SDK and backend in one repository

The SDK and the backend are separate Python packages in one repository. Python lets analytics projects import the SDK directly, while the app only needs HTTP. Keeping them together lets a change to the station model reach both packages in one commit.

## Considered options

- **A single package:** simpler, but anyone installing the SDK would also get FastAPI.
- **Publishing the SDK to PyPI:** easier to install, but a public commitment nobody needs yet. Other repositories install it from a Git tag instead.

## Consequences

- The backend depends on the SDK, never the reverse.
- Installing the SDK needs access to this private repository.
