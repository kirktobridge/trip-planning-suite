# Planner scripts

`planner.py` is the command line. The decision rules (listed in `SKILL.md`) are in `plib/`:

| Rule | Command | Code |
|---|---|---|
| D1 | `init` | `rules.d1_limits` |
| D2 | `plan` | `rules.d2_segments` |
| D3 | `plan` | `rules.d3_heuristics` |
| D4 | `plan`, `gateways` | `rules.d4_wave1`, `rules.plan_wave2` |
| D5 | `gateways` | `rules.d5_candidates` |
| D6 | `gateways` | `rules.d6_gateway_scan` |
| D7 | `gateways`, `confirm` | `rules.d7_cut` |
| D8 | `ingest`, `build` | `rules.option_filters`, `build.option_flags`, `build._junction` |
| D9 | `ingest`, `build` | `rules.same_city`, `build._junction` |
| D10 | `build` | `build.bag_fee` |
| D11 | `build` | `build.partial_cost`, `build.build_plans` |
| D12 | `build`, `confirm` | `build.d12_order`, `build.d12_finalists` |
| D13 | `ingest` | `rules.d13_retry` |
| D14 | `gateways` (second run) | `rules.d14_carrier_hubs` |
| D15 | `next` | `build.d15_next_step` |

Other modules: `parse_letsfg.py` (LetsFG text and JSON), `geo.py` and `data/airports.csv` (airports and distances), `state.py` (state file), `config.py` (config and overrides), `report.py` (Markdown).

## Tests

```bash
cd skills/multi-leg-trip-flight-planner && python3 -m pytest -q tests
```

- `tests/fixtures/letsfg/`: real LetsFG output, with the capture date in the test that uses it. Trim the card and instructions; keep the offer blocks exactly.
- `tests/fixtures/synthetic/`: hand-written output in the LetsFG format. Each file starts with a `SYNTHETIC FIXTURE` line.

When LetsFG changes its format (`ingest` reports "unreadable"), add the new output as a fixture, add a test that fails, then fix `parse_letsfg.py`.

## Changing a rule

1. Change the code and its test.
2. Put each new number in `config.yaml`, with a change-log line.
3. If the rule changes what the model does, change `SKILL.md`.
