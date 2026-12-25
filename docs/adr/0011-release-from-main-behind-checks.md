# Release from main once checks pass

Work is committed straight to `main`, without pull requests, because one person maintains the project. Each push deploys to production, but Vercel keeps the previous version live until the tests, type check, lint and format check pass on GitHub.

Commit messages follow Conventional Commits, so the history shows what changed and what breaks.

## Consequences

- Nobody reviews a change before it goes live. The checks are the only safeguard.
- Vercel matches the GitHub jobs by name, so renaming a job means updating Vercel too.
- Force pushing to `main` is allowed when history must be rewritten. Release tags are never moved, because other projects install from them.
