# MCP server: `bcn-bicing-mcp`

**State:** agreed on 30 December 2026, and being built. The server is online at `https://bcn-bicing.vercel.app/mcp`, for its owner only. Every tool that reads has worked there from Claude Code with a real account. One real reservation was confirmed on the page, from Muse, and Bicing accepted it. Another, from Claude Code at a station with no bikes, was refused as expected. In Muse, station search and ride totals have worked too: see [Build order](#build-order).

A hosted server that lets an AI assistant look up live Bicing stations, read a person's own Bicing account and reserve a bike. It is an experiment, for learning how MCP works. MCP is the standard way to give an assistant extra tools.

## How it works

You give the assistant the server's address, such as `https://bcn-bicing.vercel.app/mcp`, and sign in once in the browser. It uses MCP's "streamable HTTP" transport.

In Claude Code, the plugin adds the address for you:

```
/plugin marketplace add felipeall/bcn-bicing
/plugin install bicing@bcn-bicing
```

This repository is the marketplace. [`plugins/bicing`](../plugins/bicing) has only the server's address, so there is nothing to keep in step but that. It has no version number, so each change to it counts as a new version.

- **For its owner first, then for anyone.** Everyone signs in and uses their own SMOU account, and the code never assumes a single person. Every tool needs the sign-in, `nearest_stations` included. Sign-up opens last: see [Before opening it](#before-opening-it).
- **Two separate sign-ins.** A login service proves to the server who you are. The server reaches SMOU and Bicing with a session that each person gives it from their own computer. See [Signing in](#signing-in).
- **Always live.** Each question goes to Bicing or SMOU through the SDK. There is no cache for now. Opening the server may need one for stations.

## Tools

| Tool | What it does |
|---|---|
| `nearest_stations` | The stations closest to a location, with bikes and docks |
| `ride_stats` | Your ride totals |
| `account_status` | Your plan, and whether you can rent and reserve now |
| `trips` | Your trips, one page at a time, for a period |
| `open_trips` | Rides in progress |
| `reservations` | Your current reservations |
| `reserve_bike` | **Reserves a bike**, after you confirm if the server asks for it |
| `wait_for_page` | What you did on a page of the server, such as confirming |

All but `reserve_bike` only read. All but `nearest_stations` and `wait_for_page` need your SMOU session, and all of those but `ride_stats` need Bicing's API key too, which is set on the server and used for everyone. If something is missing or refused, the tool says what to do.

### `nearest_stations`

It takes the same parameters as the [API route](./API.md#responses): `lat`, `lon`, `k` (5 by default, up to 50) and `status` (`all` or `in_service`). It returns `fetched_at` and the closest stations, each with `distance_m` and the full [station](../sdk/docs/SDK.md#station).

It takes coordinates only. The assistant turns a landmark or address into coordinates, and can get them wrong.

### `reserve_bike`

It takes a `station_id` and a `bike_type`, mechanical or electric. A reservation lasts about 5 minutes, cannot be cancelled, and counts as a strike if it is not used.

**The confirmation is off on the owner's server**, [as the owner decided](./adr/0024-let-the-owner-turn-off-the-confirmation.md): the assistant reserves as soon as you ask, and can keep trying after a refusal for as long as you want. `CONFIRM_RESERVATIONS` turns it on, which is the default. Step 2 only applies then.

1. **It checks first**, and stops if you already have a reservation or Bicing says you cannot reserve. It does not check whether there are bikes. Bicing refuses if there are none, and by its rules also if there is [only one of the type](../sdk/docs/ROUTES.md#reservations), and [that is not a strike](./adr/0016-let-an-assistant-reserve-only-with-confirmation.md).
2. **It asks you, not the assistant.** The server opens a confirmation in the assistant's app (MCP's "elicitation") with the station's name, the bike type, and a warning about the strike. It leaves out how many bikes are there, because a question that changes while you read it must be asked again. A Claude Code hook can answer confirmations for you, so do not set one for this server. If you decline, nothing is reserved. An answer only counts for the person who was asked, for that station and bike, and for 5 minutes. It needs an app that supports MCP's version of 28 July 2026, as Claude Code does.

   **In other apps, such as Muse, it returns a link instead**, and reserves nothing. You open it, sign in, and confirm or decline on the server's page. The link works once, for 5 minutes, and only for you. The page only accepts a sign-in made there, so an assistant cannot confirm with its own token. The assistant learns what you did with [`wait_for_page`](#wait_for_page). The server's pages remember you in that browser for 30 days, so you sign in once. Disconnecting SMOU forgets every browser. Do not let an assistant open the link for you.
3. **It sends the request once.** It never retries.
4. **It reports what happened:** reserved, refused, unclear, declined, or closed without an answer. If Bicing names another station than the one asked for, it warns you. After an error or an unclear answer, it reads your reservations and returns them, and tells the assistant not to try again without you.

### `wait_for_page`

When the server gives the assistant a link for you, to confirm a reservation or to connect SMOU, the assistant shows it and then waits with this tool. So you do not have to tell it when you are done. It takes the `page_id` that came with the link, and returns as soon as something happens:

| Outcome | What happened |
|---|---|
| `waiting` | You have not finished. The tool answers this after 25 seconds, because apps limit how long a tool may take, and the assistant asks again |
| `closed` | You left the page without finishing. The link still works until it runs out |
| `expired` | You did not finish in time: 5 minutes to reserve, 10 to connect |
| `declined` | You chose not to reserve |
| `reserved`, `refused`, `unclear` | You confirmed, and this is what Bicing answered |
| `failed` | You confirmed, but nothing was sent to Bicing, with the reason |
| `connected`, `disconnected` | What you did with your SMOU account |

An open page tells the server so every 3 seconds. After 10 seconds without it, you have left. A phone also stops a page that is not on the screen, so switching to another app counts as leaving. The tool cannot confirm or connect anything, and only sees your own pages.

## Signing in

### You, to the server

The server follows MCP's standard for hosted servers, OAuth, with [WorkOS AuthKit](https://workos.com/docs/authkit/mcp) as the login service. The assistant opens its page in your browser, and you sign in with Google or GitHub.

The server checks every request itself: the token must come from our AuthKit and be meant for this server. The user ID in it decides whose session is used, and nothing the assistant sends can change that.

### Who may use it

One setting on the server, `ALLOWED_USERS`, decides it:

| Value | Who may use the server |
|---|---|
| Not set | Nobody |
| User IDs | Only those people. At first, only the owner |
| `*` | Anyone who signs in |

Opening the server means changing this to `*`, and allowing sign-up in AuthKit. Another setting, `ACCOUNT_TOOLS`, turns every account tool off.

### The server, to SMOU

SMOU has no page where a person can allow another app, so we have our own. There are two ways to reach it, and we are [comparing them](#comparing-the-two-ways-to-connect):

| | The server's page | The command |
|---|---|---|
| **How** | Open `https://bcn-bicing.vercel.app/connect` | `uvx bcn-bicing-mcp connect https://bcn-bicing.vercel.app/mcp` |
| **Where the page comes from** | Our server | The person's own computer |
| **Works on** | Any device with a browser | A computer |
| **Can an assistant start it?** | Yes, by giving the link | Yes, by running it |

Both do the same:

1. The person signs in to the server in the browser, as an assistant's app does, so the token is only good for this server. The server then knows whose session it is about to get, and people who may not use it are told before they type a password.
2. The page asks for the SMOU email and password. The browser sends them straight to SMOU, and our server never receives them.
3. The server gets the session, refreshes it at once to check that it works, and stores it encrypted under that person's user ID.

The command's page has a secret address that only this computer can reach. It closes after connecting, or after 5 minutes. With `--terminal`, the command asks for the password in the terminal instead, for computers without a browser window.

When SMOU is not connected, the tools answer with the page's address. They will also give the command once it is on PyPI. Until then, somebody else could publish a package with that name.

A session lasts 24 hours. When it has expired, the server refreshes it and saves the new one, one request at a time. If SMOU refuses, the tools ask the person to connect again. **This happens every 3 days and 17 hours**, because refreshing does not extend the sign-in.

The page's **Disconnect** button and the command `disconnect` delete everything stored for that person, except what they did on a page in the last 30 minutes. It is also deleted after 30 days without use.

### Where secrets are

| Secret | Where |
|---|---|
| SMOU password | Nowhere. The browser sends it to SMOU when connecting |
| Each person's SMOU session | The database, encrypted |
| Bicing's API key, encryption key and database address | Vercel's settings |

[Settings](#settings) lists them. None is ever in this repository, and no tool accepts or returns one.

## Settings

The hosted server starts from `mcp/main.py`, with these environment variables:

| Variable | What it is |
|---|---|
| `PUBLIC_URL` | The server's address, without `/mcp`. Tokens must be meant for this address with `/mcp`, so WorkOS needs that as a resource indicator |
| `AUTHKIT_URL` | Our AuthKit's address |
| `REDIS_URL` | The database's address, with its password |
| `ENCRYPTION_KEY` | 32 random bytes in base64, from `openssl rand -base64 32`. Changing it makes everyone connect again |
| `BICING_API_KEY` | The official app's key |
| `ALLOWED_USERS` | See [Who may use it](#who-may-use-it) |
| `ACCOUNT_TOOLS` | `false` turns every account tool off |
| `CONFIRM_RESERVATIONS` | `false` lets assistants reserve without asking the person. It is `true` if not set |

In WorkOS, apps must be able to register themselves: turn on both Client ID Metadata Document and Dynamic Client Registration.

## Hosting

Vercel's free Hobby plan, as the project `bcn-bicing-mcp` at `bcn-bicing.vercel.app`, and Upstash for Redis from Vercel's Marketplace, on its free plan. Setting it up takes these steps:

1. **Project.** Root Directory `mcp`, with files outside it included in the build, because it uses the sibling `sdk` package. Region Paris (`cdg1`), next to the API.
2. **Database.** Upstash in Vercel's Marketplace, close to Paris. Eviction stays off, so a full database refuses new sessions and never drops one silently. The owner accepts Upstash's terms.
3. **Settings**, for production only, so previews cannot reach anyone's session. The owner adds `BICING_API_KEY`. The rest are in [Settings](#settings).
4. **WorkOS.** The server's address with `/mcp` becomes a resource indicator. We use WorkOS's Staging environment while the owner is the only user.
5. **Checks.** Before anyone connects: requests without a token are refused, and the connect page loads.
6. **Deploying.** The project is connected to the repository, so merging into `main` deploys it once the GitHub checks pass, as with [the API](./API.md#hosting). Previews are built too, but have no settings, so they only show errors. Do not skip them with an Ignored Build Step: Vercel then skipped production as well.

## Privacy

- **The assistant's provider sees what the tools return**, including your trips with their times and stations.
- Your session and answers pass through Vercel, because the server runs there. WorkOS knows who signed in, but sees no Bicing data.
- `account_status` leaves out your name, email, phone number and card codes. Trips leave out the QR codes that unlock bikes.
- The server keeps what you did on a page for 30 minutes, with the reservation if there is one, so that the assistant can learn it.
- Apart from that, it does not log or store locations, trips or answers, never logs a session, and does not send the location to Bicing.

## Not included

- Unlocking a bike, which has never been tested against Bicing.
- Payment cards, tickets, private vehicles, saved places and the SMOU profile.
- Predictions, metro, bus and routes.

## Code

- A third package in the workspace, in `mcp/`. It uses [FastMCP](https://gofastmcp.com), version 4, with its login for AuthKit. The database is a small Redis from Vercel's Marketplace, holding one record per person. The package depends on the SDK and not on the backend, and is published to PyPI so that people can run `connect`.
- Its own Vercel project, so accounts and secrets stay away from the public API. Merging into `main` deploys both.
- The distance search moves from the backend to a new SDK helper, `find_nearest`, which the backend and the MCP server both use. The API's responses stay the same.

## Build order

1. Measure how long SMOU lets a session be refreshed, with `mcp/scripts/measure_session.py`. The owner runs it. *Done: 3 days and 17 hours.*
2. `find_nearest` in the SDK, and the tools that read, run on this computer. *Done.*
3. `reserve_bike`, with made-up answers in place of Bicing. *Done. Accepting, declining and closing the confirmation all work in Claude Code with the [demo](./DEVELOPMENT.md#run-the-mcp-server), also when it skips permission prompts. The page for other apps works in a browser.*
4. The login service, the database, and both ways to connect. *Written. Signing in from Claude Code works with the real WorkOS and the server on this computer. Both ways to connect work with the real SMOU too.*
5. Deployment, following [Hosting](#hosting). Only the owner may use it. *Done on 30 December 2026, from the branch. Merging does not deploy it yet.*
6. Opening sign-up, with the owner's approval, once [everything it needs](#before-opening-it) is ready.

## Comparing the two ways to connect

Each works in a browser with a made-up SMOU and login service. Now each is tried by the owner with the real ones. We look at whether it works, how many steps the person takes, and whether the assistant could see the password.

| Where | The server's page | The command |
|---|---|---|
| Claude Code | Works. It gave the link by itself | Works. It must be told about the command until that is on PyPI |
| A phone | Works | Cannot work |
| Muse, with its password vault | Muse uses the account once the owner has connected it. Its vault is not tried | Not tried. It may run in Muse's own computer |

## Before opening it

- **A public page** that says the server is unofficial, what it stores and for how long, who sees it, what can go wrong, and how to delete everything.
- **Limits** on requests and on connecting, for each person and overall.
- **The confirmation of reservations turned on again**, with `CONFIRM_RESERVATIONS`.
- **Two switches** for the owner, tried out: `ALLOWED_USERS` and `ACCOUNT_TOOLS`.
- **A check of privacy law** and of SMOU's terms. We are not lawyers, and the owner decides.
- **A few weeks** of the owner using it alone.

## Done when

- An assistant answers "electric bikes near Plaça Catalunya" with counts that match the API.
- Signing in works from Claude Code. A token meant for another server and a request without a token are refused, and one person can never reach another's session.
- An expired session is refreshed, and a refused one leads to a clear message.
- Each account tool that reads has worked with a real account.
- The confirmation appears in Claude Code, also when it is set to skip permission prompts, and declining it reserves nothing. This is tried with made-up answers in place of Bicing.
- Tests run on made-up or saved responses, and call the tools through MCP. They cover declining, an app without confirmations, an assistant that tries to confirm by itself, a refusal, an unclear answer and an error.

While we build it, a real reservation is made only when the account's owner decides to.
