# Routes

A catalogue of Bicing's and SMOU's routes, as a reference for deciding what the SDK and API should cover. Nothing here is part of the SDK yet. The routes come from Bicing's own feed index, the scripts of SMOU's website, and [bicing-client](https://github.com/NikitaVoitik/bicing-client/blob/main/docs/API.md). Apart from GBFS, none is documented by its owner, so each may change or disappear.

**Checked** means that the route answered on 28 December 2026. Account routes were checked with SMOU's website sign-in. This lists only what each route returns in general terms, never captured data. A route will need a known request and response shape before it can be added, since the SDK parses both with Pydantic.

| Short name | Address |
|---|---|
| `gbfs` | `https://barcelona.publicbikesystem.net/customer` |
| `pbsc` | `https://barcelona.publicbikesystem.net/customer/v3` |
| `maas` | `https://api.bsmsa.eu/ext/srvl/bsm/maas/app` |
| `maps` | `https://api.bsmsa.eu/ext/srvl/bsm/smou/maps` |
| `web` | `https://www.bicing.barcelona` |

## 1. Public reads: no sign-in

| Route | Returns | Checked |
|---|---|---|
| `gbfs /gbfs/v3.0/{feed}` | GBFS 3.0: `gbfs`, `gbfs_versions`, `station_information`, `station_status`, `vehicle_types`, `system_information`, `system_pricing_plans`, `system_regions`, `geofencing_zones` | Yes |
| `gbfs /gbfs/v2/{language}/{feed}` | GBFS 2.3: the same feeds, in `en`, `es`, `ca`, `fr` and `nl` | Index and some feeds |
| `gbfs /ube/gbfs/v1/{language}/{feed}` | GBFS 1.1: `station_information`, `station_status`, `system_information`, `system_pricing_plans`, `system_regions`, `nearby_stations` | Index and status |
| `web /get-stations` | The website's station list | Yes |
| `maps /api-pois/bicing/stations/availability` | The SMOU app's station list | Yes |
| `maps /geoserver/maas/ows` | Map layers, as GeoJSON: Bicing and AMBici stations | No |
| `maas /bicing-api/bicing-dispo/probability-predictions` | Chance of finding a bike at a time | Yes |
| `maas /bicing-api/bicing-dispo/occupation-predictions` | Expected number of bikes at a time | Yes |

## 2. Bicing account reads

| Route | Returns | Checked |
|---|---|---|
| `maas /v5/oauth/token` (POST) | Sign-in, and refresh | Sign-in only |
| `pbsc /profile` | The whole profile | Yes |
| `pbsc /profile/subscriptions` | Plans | Yes |
| `pbsc /profile/keys` | Cards and virtual keys | Yes |
| `pbsc /profile/trips`, `/profile/trips/{id}` | Trips by period and page, open trips, one trip | Yes |
| `pbsc /profile/reservations` | Reservations | Yes, but empty |
| `maas /v5/pbscproxy/keys`, `/subscriptions`, `/stats` | The same through SMOU, and ride statistics | Yes |
| `maas /bicing-api/bicing/info/{userId}` | Link between the SMOU and Bicing accounts | Yes |

## 3. SMOU account reads

| Route under `maas /v5` | Returns | Checked |
|---|---|---|
| `/users/{userId}` | SMOU profile | Yes |
| `/users/{userId}/services`, `/paymentStatus`, `/legal`, `/legal/bsm`, `/serviceConditions/service/{id}` | Services, unpaid amounts, accepted terms | Yes |
| `/services/all/status`, `/services/{agilPark,apparkb,endolla}/status` | What is active now | Yes |
| `/services/endolla/subscriptions` | Charging plans | Yes |
| `/subscriptions?serviceId=` | Subscriptions | Yes |
| `/tickets` | Charges and tickets | Yes |
| `/movements`, `/veCards` | Movements, vehicle cards | Yes, but empty |
| `/vehicles` | Vehicles | Yes |
| `maas /payments-api/creditcards` | Saved cards, partly hidden | Yes |
| `maas /bookmarks-api/bookmarks` | Favourite places | Yes |

## 4. SMOU reference data

All under `maas /v5`, all checked: `/appInit`, `/webInit`, `/cities`, `/cities/all`, `/countries`, `/services`, `/zoneTypes`, `/electricGroups`, `/creditcardStatus`, `/ticketTypes`, `/privacyPolicies`, `/serviceConditions`, `/htmlParams` (not JSON), `/incidences/subjects` (empty).

## 5. Actions: they change something

None has been tried with the website sign-in.

| Route | Does | Schema known |
|---|---|---|
| `pbsc /profile/reservations` (POST) | Reserves a bike. It cannot be cancelled, and an unused one counts as a strike | Yes |
| `pbsc /bikes/{bikeId}/geofence-unlock` (POST) | Unlocks a bike | Yes |
| `maas /v5/oauth/logout` | Signs out | Partly |
| `maas /v5/pbscproxy/keys/{id}/activate`, `/assign`, `/deactivate`, `/disable` | Manages cards | No |
| `maas /bicing-api/pbscproxy/subscription/{id}/autorenew` (PATCH) | Turns auto-renew on or off | No |
| `maas /v5/pbscproxy/purchaseProduct` (POST) | Buys a plan | No |
| `maas /v5/users/{userId}/bicing`, `/bicing/minors` (POST) | Joins Bicing | No |
| `maas /v5/users/{userId}` (PUT, DELETE), `/avatar`, `/terms`, `/services/{id}` | Changes or deletes the SMOU account | No |
| `maas /v5/vehicles…`, `/veCards…` (POST, PUT, DELETE) | Manages vehicles and their cards | No |
| `maas /v5/incidences` (POST) | Reports a problem | No |
| `maas /v5/payment/creditcard…`, `/creditcards/addon/…` | Adds or removes a payment card | No |

## 6. Known, but not usable yet

- **Refused with the website sign-in (403):** `/users/{userId}/detailed`, `/users/{userId}/runapp`, `/userStatus`, `/thirdStatus`, `/notificationTypes`, `/modifierOrigins`, `/modifierTypes`, `/notifications/unreads`, `/users/paymentStatus`, `/bicing-api/relink/status`, `/communications-api/…`. Some may need the iPhone app's sign-in.
- **Error or no answer:** `/subscriptions-v2`, `/vehicles/all`, `/vehicles/eco`, `/transactions`, `/monthlyExtracts/{year}/{month}`, `/settings-api/menus/active`. Some may need parameters we do not know.
- **Not found (404):** `/smouStatus`, `/statisticsStatus`, `/ticketStatus`, `/users/{userId}/terms`, `/creditcards`, `/oauth/me`, and the `/services/endolla` routes under `/endolla-api`. The old `api.bsmsa.eu/ext/api/bsm/chargepoints` is also gone, and its GBFS feed answers 503.

## 7. Left out

- **Administration:** listing, blocking or unblocking users, and changing SMOU's settings, policies or terms. These are for SMOU's staff.
- **`preapi.bsmsa.eu`:** SMOU's test system.
