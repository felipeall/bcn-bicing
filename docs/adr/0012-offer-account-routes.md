# Offer account routes to SMOU users

## Status

Accepted

## Context

An app may need more than station data, such as whether its user's account may rent and reserve. Bicing answers these requests only with a SMOU sign-in and the API key built into the official app. That key identifies the app, not a person.

Offering this raises four questions:

- **Where:** a separate backend would keep passwords away from the public API, but means two apps to run and deploy, and two addresses for an app to call.
- **Who:** accepting only one configured email would keep strangers out, but adds a setting. SMOU's password is what protects an account.
- **Which sign-in:** SMOU's iPhone app needs a private client secret and a code sent to the user. Its website needs neither, and Bicing accepts its sign-in for reading an account.
- **How clients stay signed in:** a session token sends the password less often, but adds routes to sign in, refresh and sign out, and the app must handle tokens that expire. Signing in to SMOU for every request avoids that, but is slow and may reach SMOU's rate limit.

## Decision

The API has account routes, for any SMOU account, beside the open station routes ([ADR 0008](./0008-open-station-data.md)). They are off by default: a server without Bicing's API key offers station data only.

Clients send the SMOU email and password with every account request. The server signs in as SMOU's website and reuses that sign-in until SMOU says it expires. It keeps sign-ins only in memory, and never keeps the password.

Account responses are private: they are never cached, and other websites cannot read them. The SDK does not include SMOU or accounts.

## Consequences

- There is one app to run and deploy, and one address to call.
- Clients need only an email and password, with no tokens to store or renew.
- Apps must store the password, and it passes through the same server as public traffic.
- Anyone can use a server with these routes to try passwords at SMOU. That could lock accounts or get the server blocked, so a public server needs rate limiting first.
- After a password change, the old password can keep working until that sign-in expires.
- We never sign out at SMOU, so its sessions stay open until they expire.
- Bicing may refuse the website's sign-in for reservations. Offering them would then need the iPhone app's.
- SMOU's sign-in and Bicing's account API are undocumented. Using them may break their terms, and they can change or block us without notice.
