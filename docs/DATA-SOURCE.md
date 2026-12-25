# Data source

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

## Bike types

Only vehicles whose `form_factor` is `bicycle` are grouped, using `propulsion_type`:

| `propulsion_type` | Group | Types in use |
|---|---|---|
| `human` | Mechanical | `ICONIC`, `FIT` |
| `electric_assist` | E-bike | `BOOST`, `EFIT` |

Any other or unknown type counts only towards `available`.

## Other sources

[ADR 0002](./adr/0002-gbfs-3-as-the-only-source.md) explains why we do not use GBFS 2.3 or Smou's API. Open Data BCN publishes monthly archives, which are not live but are useful to analytics projects.

## References

- [GBFS 3.0 index for Bicing](https://barcelona.publicbikesystem.net/customer/gbfs/v3.0/gbfs.json)
- [GBFS specification and catalogue](https://github.com/MobilityData/gbfs)
- [Open Data BCN: station status and history](https://opendata-ajuntament.barcelona.cat/data/en/dataset/estat-estacions-bicing)
