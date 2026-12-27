# API: `bcn-bicing-api`

**State:** live at https://bcn-bicing-api.vercel.app.

Built with FastAPI. The station routes are public, with no API keys. A server can also offer [account routes](#account-routes); they are off by default.

## Routes

| Route | Purpose |
|---|---|
| `GET /api/v1/stations` | All listed stations |
| `GET /api/v1/stations/{id}` | One station by station ID |
| `GET /api/v1/stations/nearest?lat=&lon=&k=&status=` | The `k` stations closest to a location |
| `GET /api/v1/health` | Confirms the backend is running. Never calls Bicing |

FastAPI also generates interactive documentation at `/docs`, where `/` redirects, and the OpenAPI description at `/api/v1/openapi.json`.

Breaking changes go under a new version, such as `/api/v2`, so existing clients keep working. New fields are not breaking.

## Responses

`GET /api/v1/stations`

```jsonc
{
  "fetched_at": "2026-12-25T22:30:04Z",
  "stations": [
    {
      "id": "1",
      "city_station_number": "1",
      "name": "GRAN VIA CORTS CATALANES, 760",
      "address": "GRAN VIA CORTS CATALANES, 760",
      "post_code": "08013",
      "district": { "code": "02", "name": "Eixample" },
      "neighbourhood": { "code": "05", "name": "el Fort Pienc" },
      "lat": 41.3979779,
      "lon": 2.1801069,
      "capacity": 46,
      "is_installed": true,
      "is_renting": true,
      "is_returning": true,
      "bikes": { "available": 27, "mechanical": 18, "ebike": 9, "disabled": 2 },
      "docks": { "available": 17, "disabled": 0 },
      "last_reported": "2026-12-25T22:28:55.262000Z"
    }
    // ...
  ]
}
```

`GET /api/v1/stations/{id}` returns `{ "fetched_at": ..., "station": { ... } }`.

`GET /api/v1/stations/nearest?lat=41.3870&lon=2.1700` returns the closest stations first:

```jsonc
{
  "fetched_at": "2026-12-25T22:30:04Z",
  "stations": [
    { "distance_m": 142, "station": { "id": "...", "name": "..." /* ... */ } }
    // ...
  ]
}
```

| Parameter | Default | Meaning |
|---|---|---|
| `lat`, `lon` | Required | The location, in degrees |
| `k` | 5 | How many stations to return, from 1 to 50 |
| `status` | `all` | `all` includes every listed station. `in_service` includes only those that are installed, renting and accepting returns |

- `distance_m` is the straight-line distance in whole metres.
- A station in service can still have no bikes or no docks, or an old `last_reported`.

`GET /api/v1/health` returns `{ "status": "ok" }`.

Field meanings, nullable fields and warnings are in [SDK: Station](./SDK.md#station).

Two times matter:

- **`fetched_at`**: when we fetched the station status from Bicing.
- **`last_reported`**: when that station last reported to Bicing.

| Status | When | Body |
|---|---|---|
| 404 | The station ID is not listed | `{ "detail": "Station not found" }` |
| 422 | A parameter is missing or invalid | FastAPI's list of what is wrong, under `detail` |
| 503 | Bicing is failing and we have no data less than 1 hour old | `{ "detail": "Bicing data is unavailable" }` |

## Account routes

For a person's own SMOU account. They exist only when `BICING_API_KEY` is set; otherwise they return 404 and are missing from `/docs`.

| Route | Purpose |
|---|---|
| `GET /api/v1/me` | Whether the account may reserve and rent |

- **Email and password:** every request sends the SMOU email and password with HTTP Basic authentication, in UTF-8. Any SMOU account works.
- **Sign-ins are reused:** the backend signs in to SMOU, as its website, and keeps the token in memory until a minute before it expires, using the `expires_in` in SMOU's answer. Requests with the same email and password reuse it. If Bicing refuses a kept token, the backend signs in again once.
- **Nothing is written to disk**, and the password is not kept, only a keyed hash of it. Each instance has its own memory, so a new one signs in again.
- **The key:** Bicing refuses account requests without the official app's API key, even with a valid sign-in.
- **Never cached:** every response has `Cache-Control: no-store`.
- **No CORS headers:** other websites cannot read the responses.
- **No automatic retries**, except after a refused token, when nothing was carried out: a future reservation can never be made twice.
- **Before turning them on in production,** add rate limiting.

| Status | When |
|---|---|
| 401 | The email and password are missing, or SMOU refused them. After a password change, the old one can keep working until SMOU's token expires |
| 429 | SMOU or Bicing is limiting requests |
| 502, 504 | SMOU or Bicing failed, or did not answer in time |

## Caching

The backend calls Bicing only when a request arrives and the cache has expired.

| Data | Fresh for |
|---|---|
| Station status | 30 seconds |
| Station information and vehicle types | 10 minutes |

- **Two layers:** Vercel's CDN, plus a small in-memory cache for requests the CDN misses.
- **The layers must not add up.** Set `s-maxage` and `stale-if-error` from the time remaining since `fetched_at`, not to fixed values.
- **Simultaneous requests** within one instance share a single upstream call.
- **Each feed is cached separately.** If only one fails, its old data is joined with fresh data from the others.
- **If Bicing fails**, serve the last good data for up to 1 hour with its original `fetched_at`, then return 503. This is best effort, because a new instance or CDN region may have nothing cached.
- **After a failed call**, wait 10 seconds before asking for that feed again. Requests in between get old data or a 503 straight away.
- **Error responses and the health route are not cached.**
- **Browsers do not cache** (`max-age=0`), so a reload always asks the CDN.
- **No `stale-while-revalidate`:** with little traffic, it could serve data that is many minutes old.
- **Settings:** these times are defined in `api/app/core/config.py`, and environment variables with the same names override them.
- Neither cache is shared globally, so Bicing may get more than one request per cache period.

## CORS

Any website may call the station and health routes. Every response from them carries `Access-Control-Allow-Origin: *`, whether or not the request has an `Origin` header, and none carries `Vary: Origin`. The CDN can then share one copy between all websites. Starlette's `CORSMiddleware` does neither, so we set the headers ourselves.

## Hosting

Vercel's free Hobby plan. No Redis, database or always-on machine.

The Vercel project is `bcn-bicing-api`. These are project settings, not files in this repository:

- **Root Directory** is `api`, with files outside it included in the build, because the backend uses the sibling `sdk` package.
- **Region** is Paris (`cdg1`). Vercel's default is in the US. An `api/vercel.json` would be ignored when deploying from the repository root with the CLI.
- **Deployment Checks** hold production until the GitHub jobs `Checks (Python 3.12)` and `Checks (Python 3.15)` pass. They are matched by name, so renaming a job or changing its Python version means updating them in Vercel too.

Other requirements:

- **Commit author:** Vercel blocks a deployment when it cannot match the latest commit's author to the owner of the Vercel account. Connect GitHub to that account, or add the commit email to it.
- **Entrypoint** is `api/app/main.py`, which Vercel finds by its name and location.

References:

- [Vercel: FastAPI](https://vercel.com/docs/frameworks/backend/fastapi)
- [Vercel: cache headers](https://vercel.com/docs/caching/cache-control-headers)
