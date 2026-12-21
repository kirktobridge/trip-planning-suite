# Trip input and state file

The terms in this file have the meanings in the "Terms" table of `SKILL.md`.

## Trip input (written by you)

Before `planner.py init`, write the answers from Phase 0 and the segment map from Phase 1 to one JSON file. This is the only semantic input to the scripts. All other data comes from the scripts or from the search tool.

```json
{
 "home": "CLT",
 "nearby_hubs": [],
 "party": {"adults": 2, "children": 0, "infants": 0},
 "checked_bags": 1,
 "currency": "USD",
 "regions": [
  {"name": "Jordan", "entry": "AMM", "exit": "AMM", "days": 5},
  {"name": "Egypt", "entry": "CAI", "exit": "CAI", "days": 11}
 ],
 "fixed_events": [{"name": "Jordan tour start", "date": "2027-07-24", "region": 0}],
 "start_date": null,
 "travel_window": null,
 "preferred_gateways": [],
 "gateway_probe_places": ["Europe"],
 "user_values": {"defaults.time_value_per_traveler_per_hour": 40},
 "extra_airports": {}
}
```

| Key | Content |
|---|---|
| `home` | The airport code of home. |
| `nearby_hubs` | Nearby hubs that the user accepts (P3). Empty if the user does not accept them. |
| `party` | The number of adults, children (2–11) and infants. |
| `checked_bags` | Checked bags for each traveler. |
| `regions` | The regions in order. `entry` and `exit` are the airports from Phase 1 step 3. `days` is the number of days in the region. |
| `fixed_events` | Fixed events. `region` is the index of the region in `regions`. The first region needs an event or `start_date`. |
| `start_date` | The arrival date in the first region, if there is no fixed event for it. |
| `travel_window` | `["YYYY-MM-DD", "YYYY-MM-DD"]` if the user gives a travel window. |
| `preferred_gateways` | The preferred gateway cities of the user, as airport codes. |
| `gateway_probe_places` | The continents or regions for the gateway probes, for example `"Europe"`. Select the areas between home and the regions. |
| `user_values` | Each answer from the user that replaces a config value, as `"section.key": value`. Example: `"defaults.night_arrivals_acceptable": false`. The scripts refuse an unknown key. |
| `extra_airports` | Airports that are not in `scripts/plib/data/airports.csv`. Add them with `planner.py airport-add`. |

## State file (written by the scripts)

Do not edit the state file by hand. The scripts read and write it.

| Key | Content | Written by |
|---|---|---|
| `trip` | The trip input. | `init`, `airport-add` |
| `limits` | The hard limits and defaults after D1. `defaults_used` lists the D1 defaults that the user did not answer. | `init` |
| `budget` | The allowance and the units for each wave. | `init` |
| `segments` | The dated segments (D2). | `plan` |
| `heuristics` | The heuristics that apply (D3). | `plan` |
| `searches` | Each planned search and probe: `id`, `wave` (`1`, `2`, `3`, or `R` for a retry), `purpose`, `tool`, `args`, `cost`, `status` (`planned`, `done`, `empty`, `cut`, `unreadable`). | `plan`, `gateways`, `ingest`, `confirm` |
| `options` | Each flight option from each result. `removed` lists the hard limits that it exceeds. | `ingest` |
| `probes` | The places from the gateway probes. | `ingest` |
| `service_facts` | C1, C2 and R2 facts. | `ingest` |
| `gaps` | Routes with no options after the retries (R3). | `ingest` |
| `gateway` | The D6 decision and the D5 lists. | `gateways` |
| `plans`, `finalists` | The plans in order (D11, D12) and the finalists. | `build`, `confirm` |

## Search purposes

| Purpose | Search |
|---|---|
| `baseline_out`, `baseline_ret` | The single-ticket baselines. |
| `internal` | A segment between two regions. |
| `hub_longhaul`, `positioning` | P3: the long segment from a nearby hub, and the positioning flight to it. |
| `probe` | A gateway probe. |
| `gw_out_1`, `gw_out_2` | Home → gateway, gateway → first region. |
| `gw_ret_1`, `gw_ret_2` | Last region → gateway, gateway → home. |
