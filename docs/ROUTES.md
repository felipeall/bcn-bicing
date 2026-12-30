# Routes

Every known route of Bicing and SMOU: what it needs, what it returns, and the SDK method that uses it. Apart from GBFS, none is documented by its owner, so each may change or disappear.

The routes come from Bicing's feed index, the scripts of SMOU's website, and [bicing-client](https://github.com/NikitaVoitik/bicing-client/blob/main/docs/API.md). **Tested** means we called it on 29 December 2026 with one real account. This page describes answers in general terms and never holds captured data.

## What a route needs

| Needs | What to send |
|---|---|
| 🟢 **Nothing** | No account and no key |
| 🟡 **Sign-in** | `Authorization: Bearer <access token>`, from [signing in](#signing-in) |
| 🔴 **Sign-in + API key** | The same, plus `x-api-key`: the official app's key for Bicing. Without it Bicing answers 401, and with a wrong one 403. A refused session is a 401 too |

The rule behind it: Bicing's **account** routes need both, SMOU's **account** routes need only the sign-in, and stations, predictions and most lists need nothing.

| Short name | Address |
|---|---|
| `pbsc` | `https://barcelona.publicbikesystem.net` |
| `smou` | `https://api.bsmsa.eu/ext/srvl/bsm/maas/app` |
| `maps` | `https://api.bsmsa.eu/ext/srvl/bsm/smou/maps` |
| `web` | `https://www.bicing.barcelona` |

Each provider below has its own client inside the main one: `client.gbfs`, `client.website`, `client.maps`, `client.smou` and `client.bicing`.

## In the SDK

The helper `build_stations` joins `station_information`, `station_status` and `vehicle_types` from GBFS 3.0.

### 🟢 Nothing

**GBFS.** `{language}` is `ca`, `en`, `es`, `fr` or `nl`.

| Route | Returns | SDK method | Tested |
|---|---|---|---|
| `pbsc /customer/gbfs/v3.0/gbfs.json` | The feeds of 3.0 | `gbfs.v3.feeds` | Yes |
| `pbsc /customer/gbfs/v3.0/gbfs_versions` | The versions on offer | `gbfs.v3.versions` | Yes |
| `pbsc /customer/gbfs/v3.0/station_information` | Names, places and capacity | `gbfs.v3.station_information` | Yes |
| `pbsc /customer/gbfs/v3.0/station_status` | Bikes, docks and state | `gbfs.v3.station_status` | Yes |
| `pbsc /customer/gbfs/v3.0/vehicle_types` | Bike types | `gbfs.v3.vehicle_types` | Yes |
| `pbsc /customer/gbfs/v3.0/system_information` | About Bicing | `gbfs.v3.system_information` | Yes |
| `pbsc /customer/gbfs/v3.0/system_pricing_plans` | Prices | `gbfs.v3.pricing_plans` | Yes |
| `pbsc /customer/gbfs/v3.0/system_regions` | Nothing: empty | `gbfs.v3.regions` | Yes |
| `pbsc /customer/gbfs/v3.0/geofencing_zones` | Nothing: empty | `gbfs.v3.geofencing_zones` | Yes |
| `pbsc /customer/gbfs/v2/gbfs.json` | The feeds of 2.3 | `gbfs.v2.feeds` | Yes |
| `pbsc /customer/gbfs/v2/gbfs_versions` | The versions on offer | `gbfs.v2.versions` | Yes |
| `pbsc /customer/gbfs/v2/{language}/station_information` | Names, places and capacity | `gbfs.v2.station_information` | Yes, in English |
| `pbsc /customer/gbfs/v2/{language}/station_status` | Bikes, docks and state | `gbfs.v2.station_status` | Yes, in English |
| `pbsc /customer/gbfs/v2/{language}/vehicle_types` | Bike types | `gbfs.v2.vehicle_types` | Yes, in English |
| `pbsc /customer/gbfs/v2/{language}/system_information` | About Bicing | `gbfs.v2.system_information` | Yes, in English |
| `pbsc /customer/gbfs/v2/{language}/system_pricing_plans` | Prices | `gbfs.v2.pricing_plans` | Yes, in English |
| `pbsc /customer/gbfs/v2/{language}/system_regions` | Nothing: empty | `gbfs.v2.regions` | Yes, in English |
| `pbsc /customer/gbfs/v2/{language}/geofencing_zones` | Nothing: empty | `gbfs.v2.geofencing_zones` | Yes, in English |
| `pbsc /ube/gbfs/v1/` | The feeds of 1.1 | `gbfs.v1.feeds` | Yes |
| `pbsc /ube/gbfs/v1/{language}/station_information` | Names, places and capacity | `gbfs.v1.station_information` | Yes, in English |
| `pbsc /ube/gbfs/v1/{language}/station_status` | Bikes, docks and state | `gbfs.v1.station_status` | Yes, in English |
| `pbsc /ube/gbfs/v1/{language}/system_information` | About Bicing | `gbfs.v1.system_information` | Yes, in English |
| `pbsc /ube/gbfs/v1/{language}/system_pricing_plans` | Prices | `gbfs.v1.pricing_plans` | Yes, in English |
| `pbsc /ube/gbfs/v1/{language}/system_regions` | Nothing: empty | `gbfs.v1.regions` | Yes, in English |

**Other stations**

| Route | Returns | SDK method | Tested |
|---|---|---|---|
| `web /get-stations` | The website's stations | `website.stations` | Yes |
| `maps /api-pois/bicing/stations/availability` | The app's stations | `maps.station_availability` | Yes |
| `maps /geoserver/maas/ows`, layer `POI_BICING_V1` | Bicing stations on the map | `maps.bicing_stations` | Yes |
| `maps /geoserver/maas/ows`, layer `POI_AMBICI_V1` | AMBici stations on the map | `maps.ambici_stations` | Yes |

**SMOU**

| Route | Returns | SDK method | Tested |
|---|---|---|---|
| `smou /bicing-api/bicing-dispo/probability-predictions` | Chance of finding a bike | `smou.bike_probabilities` | Yes |
| `smou /bicing-api/bicing-dispo/occupation-predictions` | Expected number of bikes | `smou.predicted_bikes` | Yes |
| `smou /v5/appInit` | Settings of the app | `smou.app_settings` | Yes |
| `smou /v5/webInit` | Settings of the website | `smou.web_settings` | Yes |
| `smou /v5/cities` | Cities shown | `smou.cities` | Yes |
| `smou /v5/countries` | Countries | `smou.countries` | Yes |
| `smou /v5/services` | Services | `smou.services` | Yes |
| `smou /v5/zoneTypes` | Types of zone | `smou.zone_types` | Yes |
| `smou /v5/privacyPolicies` | Privacy policies | `smou.privacy_policies` | Yes |
| `smou /v5/serviceConditions` | Terms of each service | `smou.service_conditions` | Yes |
| `smou /v5/oauth/token` (POST) | A session. Needs the email and password, or a refresh token | `sign_in`, `refresh_session` | Yes |

### 🟡 Sign-in

| Route | Returns | SDK method | Tested |
|---|---|---|---|
| `smou /v5/pbscproxy/keys` | Bicing cards and virtual keys | `smou.keys` | Yes |
| `smou /v5/pbscproxy/subscriptions` | Bicing plans | `smou.subscriptions` | Yes |
| `smou /v5/pbscproxy/stats` | Ride totals | `smou.ride_stats` | Yes |
| `smou /bicing-api/bicing/info/{userId}` | Link between the SMOU and Bicing accounts | `smou.bicing_link` | Yes |
| `smou /v5/users/{userId}` | SMOU profile | `smou.user` | Yes |
| `smou /v5/users/{userId}/services` | Services in use | `smou.active_services` | Yes |
| `smou /v5/users/{userId}/paymentStatus` | Unpaid amounts | `smou.payment_status` | Yes |
| `smou /v5/users/{userId}/legal` | Accepted terms and consents | `smou.legal` | Yes |
| `smou /v5/users/{userId}/legal/bsm` | The same | `smou.bsm_legal` | Yes |
| `smou /v5/users/{userId}/serviceConditions/service/{id}` | Terms of one service | `smou.accepted_condition` | Yes |
| `smou /v5/services/all/status` | What is in use now | `smou.services_status` | Yes |
| `smou /v5/services/{agilPark,apparkb,endolla}/status` | The same, for one service | `smou.service_status` | Yes |
| `smou /v5/services/endolla/subscriptions` | Car-charging plans | `smou.charging_plans` | Yes |
| `smou /v5/subscriptions?serviceId=` | Subscriptions, with the amount paid | `smou.paid_subscriptions` | Yes |
| `smou /v5/tickets` | Charges | `smou.tickets` | Yes |
| `smou /v5/vehicles` | Own vehicles | `smou.vehicles` | Yes |
| `smou /payments-api/creditcards` | Saved cards, partly hidden | `smou.payment_cards` | Yes |
| `smou /bookmarks-api/bookmarks` | Favourite places | `smou.bookmarks` | Yes |
| `smou /v5/cities/all` | Every city | `smou.all_cities` | Yes |
| `smou /v5/electricGroups` | Groups of electric vehicle | `smou.electric_groups` | Yes |
| `smou /v5/creditcardStatus` | States of a card | `smou.card_statuses` | Yes |
| `smou /v5/ticketTypes` | Types of ticket | `smou.ticket_types` | Yes |
| `smou /v5/movements` | Unknown, so returned as plain dictionaries | `smou.movements` | Only empty |
| `smou /v5/veCards` | Unknown, so returned as plain dictionaries | `smou.vehicle_cards` | Only empty |
| `smou /v5/incidences/subjects` | Unknown, so returned as plain dictionaries | `smou.incident_subjects` | Only empty |

### 🔴 Sign-in + API key

| Route | Returns or does | SDK method | Tested |
|---|---|---|---|
| `pbsc /customer/v3/profile` | Bicing account, and whether it can reserve and rent | `bicing.profile` | Yes |
| `pbsc /customer/v3/profile/trips` | Trips | `bicing.trips`, `bicing.open_trips` | Yes, but with no open trip |
| `pbsc /customer/v3/profile/trips/{id}` | One trip | `bicing.trip` | Yes |
| `pbsc /customer/v3/profile/keys` | Cards and virtual keys | `bicing.keys` | Yes |
| `pbsc /customer/v3/profile/subscriptions` | Plans | `bicing.subscriptions` | Yes |
| `pbsc /customer/v3/profile/reservations` | Reservations | `bicing.reservations` | Yes |
| `pbsc /customer/v3/profile/reservations` (POST) | **Reserves a bike.** It cannot be cancelled, and an unused one is a strike | `bicing.reserve` | Yes: one accepted e-bike reservation. Not a refused one |
| `pbsc /customer/v3/bikes/{qrCode}/geofence-unlock` (POST) | **Unlocks a bike**, which starts a ride | `bicing.unlock` | **No.** Follows bicing-client's capture |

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

### Stations

- GBFS 3.0, the app's list and the Bicing map layer had the same 548 stations. The website also had 548.
- The app's list has one update time for all stations. The map layer and GBFS have one for each.
- Dates in GBFS 2.3 and 1.1 are seconds since 1970, and 1.1 sends `0` and `1` for true and false.
- `traffic` in GBFS 2.3 and 1.1 was always null.

### Other

- The `pbscproxy` routes returned exactly what `pbsc` does for keys and plans, without needing the API key.
- Plan dates have no time zone. They are UTC. SMOU's own dates all had one.
- `paymentStatus` uses `-1` for amounts and IDs when nothing is owed.
- Capitals vary: a key is `Activated` in the profile and `ACTIVATED` in the key list.

## Not in the SDK

- **`pbsc /ube/gbfs/v1/{language}/nearby_stations`:** listed in the index of GBFS 1.1, but it answers 400 without a location and 404 with one.
- **`smou /v5/htmlParams`:** JavaScript, not data. It holds two addresses.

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
