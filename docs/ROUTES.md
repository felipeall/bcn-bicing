# Routes

Every known route of Bicing and SMOU: what it needs, what it returns, and the SDK method that uses it. Apart from GBFS, none is documented by its owner, so each may change or disappear.

The routes come from Bicing's feed index, the scripts of SMOU's website, and [bicing-client](https://github.com/NikitaVoitik/bicing-client/blob/main/docs/API.md). **Tested** means we called it on 29 December 2026 with one real account. This page describes answers in general terms and never holds captured data.

## What a route needs

| Needs | What to send |
|---|---|
| 🟢 **Nothing** | No account and no key |
| 🟡 **Sign-in** | `Authorization: Bearer <access token>`, from [signing in](#signing-in) |
| 🔴 **Sign-in + API key** | The same, plus `x-api-key`: the official app's key for Bicing. Without it Bicing answers 401, and with a wrong one 403. A refused session is a 401 too |

The rule behind it: Bicing's **account** routes (`pbsc`) need both, SMOU's **account** routes need only the sign-in, and station data and predictions need nothing.

| Short name | Address |
|---|---|
| `gbfs` | `https://barcelona.publicbikesystem.net/customer/gbfs/v3.0` |
| `pbsc` | `https://barcelona.publicbikesystem.net/customer/v3` |
| `smou` | `https://api.bsmsa.eu/ext/srvl/bsm/maas/app` |
| `maps` | `https://api.bsmsa.eu/ext/srvl/bsm/smou/maps` |

## In the SDK

### 🟢 Nothing

`get_stations` joins the first three.

| Route | Returns | SDK method | Tested |
|---|---|---|---|
| `gbfs /station_information` | Names, places and capacity | `get_station_information` | Yes |
| `gbfs /station_status` | Bikes, docks and state | `get_station_status` | Yes |
| `gbfs /vehicle_types` | Bike types | `get_vehicle_types` | Yes |
| `smou /bicing-api/bicing-dispo/probability-predictions` | Chance of finding a bike | `get_bike_probabilities` | Yes |
| `smou /bicing-api/bicing-dispo/occupation-predictions` | Expected number of bikes | `get_predicted_bikes` | Yes |
| `smou /v5/oauth/token` (POST) | A session. Needs the email and password, or a refresh token | `sign_in`, `refresh_session` | Yes |

### 🟡 Sign-in

| Route | Returns | SDK method | Tested |
|---|---|---|---|
| `smou /v5/pbscproxy/keys` | Bicing cards and virtual keys | `get_keys` | Yes |
| `smou /v5/pbscproxy/subscriptions` | Bicing plans | `get_subscriptions` | Yes |
| `smou /v5/pbscproxy/stats` | Ride totals | `get_ride_stats` | Yes |
| `smou /v5/users/{userId}` | SMOU profile | `get_user` | Yes |
| `smou /v5/users/{userId}/paymentStatus` | Unpaid amounts | `get_payment_status` | Yes |
| `smou /v5/services/all/status` | What is in use now | `get_services_status` | Yes |
| `smou /v5/tickets` | Charges | `get_tickets` | Yes |
| `smou /v5/vehicles` | Vehicles | `get_vehicles` | Yes |
| `smou /payments-api/creditcards` | Saved cards, partly hidden | `get_payment_cards` | Yes |
| `smou /bookmarks-api/bookmarks` | Favourite places | `get_bookmarks` | Yes |

### 🔴 Sign-in + API key

| Route | Returns or does | SDK method | Tested |
|---|---|---|---|
| `pbsc /profile` | Bicing account, and whether it can reserve and rent | `get_profile` | Yes |
| `pbsc /profile/trips` | Trips | `get_trips`, `get_open_trips` | Yes, but with no open trip |
| `pbsc /profile/trips/{id}` | One trip | `get_trip` | Yes |
| `pbsc /profile/reservations` | Reservations | `get_reservations` | Yes |
| `pbsc /profile/reservations` (POST) | **Reserves a bike.** It cannot be cancelled, and an unused one is a strike | `reserve` | Yes: one accepted e-bike reservation. Not a refused one |
| `pbsc /bikes/{qrCode}/geofence-unlock` (POST) | **Unlocks a bike**, which starts a ride | `unlock` | **No.** Follows bicing-client's capture |

## What we observed

### Signing in

- We sign in as SMOU's website. The answer has an access token that lasts 24 hours, a refresh token and the user ID. Bicing accepts the same token.
- A wrong email or password is a **404** with `error_201`. A bad refresh token is a **500** with `error_501`.

### Predictions

- `timestamp` is required and must end in `Z`. Any offset, even `+00:00`, is a 500.
- Any time worked, from 2 days ago to 30 days ahead.
- They cover 561 stations: the 548 in GBFS, and 13 that GBFS does not list.

### Trips

- `period` accepts `today`, `thisweek`, `thismonth`, `lastmonth`, `thisyear`, `lastyear` and `all`, which is also the default. Anything else is a 400, including dates.
- Pages hold 50 trips. Page 1 has the newest, but **within a page the oldest comes first**. A page past the end is empty.
- `tripCount` counts the page, not all trips. Parameters for the page size are ignored.
- `duration` is in seconds.
- An unknown trip ID is a 500, not a 404.

### Tickets

- **It often fails while looking successful.** For an account that has tickets, more than half of the identical requests answered 206 with an empty list, and the others 200 with every ticket. The SDK treats every 206 as an error.
- Parameters such as `max` do nothing. A Bicing ticket's `refCode` is its trip's ID.

### Reservations

- An accepted reservation is a 200 with no `status`, and `reservationTtl` is the seconds left: 319 at first.
- `/profile/reservations` lists it straight away in the same shape, with `reservationTtl` counting down.
- A refused reservation is a 200 with the status `ABORTED`, according to bicing-client.

### Other

- The `pbscproxy` routes returned exactly what `pbsc` does for keys and plans, without needing the API key.
- Plan dates have no time zone. They are UTC. SMOU's own dates all had one.
- `paymentStatus` uses `-1` for amounts and IDs when nothing is owed.
- Capitals vary: a key is `Activated` in the profile and `ACTIVATED` in the key list.

## Not in the SDK

### 🟢 Nothing

| Route | Returns | Why not | Tested |
|---|---|---|---|
| `maps /geoserver/maas/ows` (`POI_BICING_V1`) | Stations with altitude, status and their own report time | Repeats GBFS, which is a documented standard | Yes |
| `maps /geoserver/maas/ows` (`POI_AMBICI_V1`) | AMBici stations | Another bike system | Yes |
| `maps /api-pois/bicing/stations/availability` | The app's station list | Repeats GBFS, with one time for all stations | Yes |
| `https://www.bicing.barcelona/get-stations` | The website's station list | Repeats GBFS | Yes |
| `gbfs /gbfs_versions`, `/system_information`, `/system_pricing_plans` | About the system and its prices | Not needed yet | Yes |
| `gbfs /system_regions`, `/geofencing_zones` | Nothing: both are empty | Empty | Yes |
| GBFS 2.3 and 1.1 | Older versions of the feeds | [ADR 0002](./adr/0002-gbfs-3-as-the-only-source.md) | Only the 2.3 index |
| `smou /v5/appInit`, `/webInit`, `/cities`, `/countries`, `/services`, `/zoneTypes`, `/privacyPolicies`, `/serviceConditions`, `/htmlParams` | SMOU's settings and lists | Not about Bicing | Yes |

GBFS's index is at `/gbfs.json`; without `.json` it is a 404.

### 🟡 Sign-in

| Route | Returns | Why not | Tested |
|---|---|---|---|
| `smou /bicing-api/bicing/info/{userId}` | Link between the SMOU and Bicing accounts | Repeats the service status and plan | Yes |
| `smou /v5/subscriptions?serviceId=4` | Bicing plans, with the amount paid | Repeats `get_subscriptions` | Yes |
| `smou /v5/services/{agilPark,apparkb,endolla}/status` | One service's status | Repeats `get_services_status` | Yes |
| `smou /v5/services/endolla/subscriptions` | Car-charging plans | Not about Bicing | Yes |
| `pbsc /profile/keys`, `/profile/subscriptions` | Bicing cards and plans. These also need the API key | Same as the `pbscproxy` routes, which do not | Yes |
| `smou /v5/users/{userId}/services`, `/legal`, `/legal/bsm`, `/serviceConditions/service/{id}` | Services and accepted terms | Not needed yet | Yes |
| `smou /v5/movements`, `/veCards`, `/incidences/subjects` | Unknown: all were empty | Shape unknown | Only empty |
| `smou /v5/electricGroups`, `/creditcardStatus`, `/ticketTypes`, `/cities/all` | SMOU's lists | Not about Bicing | Yes |

### Actions we have not tried

Their request shapes are unknown, and each changes an account or costs money. All are under `smou` and should need a sign-in.

- **Session:** `/v5/oauth/logout`, method unknown
- **Bicing cards and plans:** POST `/v5/pbscproxy/keys/{id}/{activate,assign,deactivate,disable}`, POST `/v5/pbscproxy/purchaseProduct`, PATCH `/bicing-api/pbscproxy/subscription/{id}/autorenew`
- **Joining Bicing:** POST `/v5/users/{userId}/bicing`, `/bicing/minors`
- **SMOU account:** PUT and DELETE `/v5/users/{userId}`, its avatar, terms and services
- **Vehicles, payment cards and incidents:** POST, PUT and DELETE on `/v5/vehicles` and `/v5/veCards`, changes to `/v5/payment/creditcard`, and POST `/v5/incidences`

### Not usable

Reported on 28 December 2026, and not tried again:

- **403 with the website's sign-in:** `/users/{userId}/detailed`, `/users/{userId}/runapp`, `/userStatus`, `/thirdStatus`, `/notificationTypes`, `/modifierOrigins`, `/modifierTypes`, `/notifications/unreads`, `/users/paymentStatus`, `/bicing-api/relink/status`, `/communications-api/…`. Some may need the iPhone app's sign-in.
- **Errors or no answer:** `/subscriptions-v2`, `/vehicles/all`, `/vehicles/eco`, `/transactions`, `/monthlyExtracts/{year}/{month}`, `/settings-api/menus/active`.
- **404:** `/smouStatus`, `/statisticsStatus`, `/ticketStatus`, `/users/{userId}/terms`, `/creditcards`, `/oauth/me`, and `/services/endolla` under `/endolla-api`.

SMOU's staff-only routes and its `preapi.bsmsa.eu` test system are left out on purpose.
