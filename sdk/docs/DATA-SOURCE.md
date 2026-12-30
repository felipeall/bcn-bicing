# Data source

This page covers station data. For accounts and predictions, see [Routes](./ROUTES.md).

Bicing publishes its live data as GBFS 3.0, an open standard for bike-share feeds. No login is needed.

Base URL: `https://barcelona.publicbikesystem.net/customer/gbfs/v3.0`

| Feed | Contains |
|---|---|
| `station_information` | Name, location, address, capacity |
| `station_status` | Bike and dock counts, operating state, last report time |
| `vehicle_types` | Which bike types are mechanical or electric |

## What we observed

Checked on 25 December 2026 against the live feeds.

| Fact | What we do |
|---|---|
| 548 stations: 544 in service, 3 not installed, 1 installed but not renting or returning | Return all of them, with the three booleans |
| `ttl` is `0`, so the feed gives no refresh guidance | Choose our own cache times |
| 542 of the 544 in-service stations had reported within 3 minutes; the other two about 6 and 35 hours earlier | Expose `last_reported` and let clients judge it |
| At 5 stations, per-type counts add up to one more than the available total | Return counts as reported |
| Station 246 shows 14 available docks but does not accept returns | Return as reported; clients must check the booleans |
| At 31 stations, capacity differs from bikes plus docks | Return `capacity` as reported |
| `short_name` holds the city station number, which differs from the station ID at 19 stations | Expose it as `city_station_number` |
| 6 stations have no `post_code` | Optional field |
| `name` is a list of translations, identical in every language | Return one string |
| `cross_street` looks like `02-Eixample/05-el Fort Pienc` | Parse it into district and neighbourhood |
| District names are squashed, such as `CiutatVella`. Neighbourhood names are not | Use the official name for the 10 known district codes; keep the reported name for any other code |

## Field mapping

Every field in the three feeds, and what it becomes in our station model. Examples are from station 1 on 25 December 2026. ✅ means same name and value, 🔄 renamed or reshaped, ❌ not in our model.

### Identity and location

From `station_information`.

| | Bicing | Our model | Example (ours) |
|---|---|---|---|
| 🔄 | `station_id` | `id` | `"1"` |
| 🔄 | `short_name` | `city_station_number` | `"1"` |
| 🔄 | `name` | `name`, as one text instead of 5 languages | `"GRAN VIA CORTS CATALANES, 760"` |
| ✅ | `address` | `address` | `"GRAN VIA CORTS CATALANES, 760"` |
| ✅ | `post_code` | `post_code` | `"08013"` |
| 🔄 | `cross_street`, first half | `district` | `{"code": "02", "name": "Eixample"}` |
| 🔄 | `cross_street`, second half | `neighbourhood` | `{"code": "05", "name": "el Fort Pienc"}` |
| ✅ | `lat` | `lat` | `41.3979779` |
| ✅ | `lon` | `lon` | `2.1801069` |
| ✅ | `capacity` | `capacity` | `46` |

### Live status

From `station_status`.

| | Bicing | Our model | Example (ours) |
|---|---|---|---|
| ✅ | `is_installed` | `is_installed` | `true` |
| ✅ | `is_renting` | `is_renting` | `true` |
| ✅ | `is_returning` | `is_returning` | `true` |
| 🔄 | `num_vehicles_available` | `bikes.available` | `27` |
| 🔄 | `num_vehicles_disabled` | `bikes.disabled` | `2` |
| 🔄 | `vehicle_types_available`, mechanical types | `bikes.mechanical` | `18` |
| 🔄 | `vehicle_types_available`, e-bike types | `bikes.ebike` | `9` |
| 🔄 | `num_docks_available` | `docks.available` | `17` |
| 🔄 | `num_docks_disabled` | `docks.disabled` | `0` |
| ✅ | `last_reported` | `last_reported` | `"2026-12-25T22:28:55.262000Z"` |

### Left out

| | Bicing | Feed | What it is |
|---|---|---|---|
| ❌ | `external_id` | `station_information` | A second, internal ID |
| ❌ | `is_charging_station` | `station_information` | Whether the station can charge e-bikes |
| ❌ | `is_virtual_station` | `station_information` | Whether it is a marked area without physical docks |
| ❌ | `rental_methods` | `station_information` | Ways to rent, such as a card or phone |
| ❌ | `rental_uris` | `station_information` | Links for renting |
| ❌ | `vehicle_types_capacity` | `station_information` | Capacity per bike type |
| ❌ | `vehicle_docks_capacity` | `station_information` | Total docks, by the bike types they accept |
| ❌ | `vehicle_docks_available` | `station_status` | Free docks, by the bike types they accept |
| ❌ | `station_id` | `station_status` | Used only to join the two feeds |
| ❌ | `name`, `max_range_meters`, `default_pricing_plan_id`, `pricing_plan_ids` | `vehicle_types` | Details of each bike type |
| ❌ | `last_updated`, `ttl`, `version` | All three | Information about the feed itself |

### Added by the API

| Our API | Where | What it is |
|---|---|---|
| `fetched_at` | Every station response | When we fetched the station status from Bicing |
| `distance_m` | `/stations/nearest` | Straight-line distance in metres |

## Bike types

The station status counts bikes by `vehicle_type_id`, and `vehicle_types` describes each one. Only types whose `form_factor` is `bicycle` are grouped, using `propulsion_type`:

| `propulsion_type` | Group | Types in use |
|---|---|---|
| `human` | Mechanical | `ICONIC`, `FIT` |
| `electric_assist` | E-bike | `BOOST`, `EFIT` |

Any other or unknown type counts only towards `available`.

## Other providers

[ADR 0002](../../docs/adr/0002-gbfs-3-as-the-only-source.md) explains why `build_stations()` and the API use GBFS 3.0. The SDK also offers [every other provider](./SDK.md#choosing-a-provider). Open Data BCN publishes monthly archives, which are not live but are useful to analytics projects.

## References

- [GBFS 3.0 index for Bicing](https://barcelona.publicbikesystem.net/customer/gbfs/v3.0/gbfs.json)
- [GBFS specification and catalogue](https://github.com/MobilityData/gbfs)
- [Open Data BCN: station status and history](https://opendata-ajuntament.barcelona.cat/data/en/dataset/estat-estacions-bicing)
