# Planner scripts

`planner.py` is the command line. The decision rules (listed in `SKILL.md`) are in `plib/rules.py` and `plib/build.py`. Each rule function has an `@rule("Dn")` tag; `python3 planner.py rules` prints which code applies each rule.

Other modules: `parse_letsfg.py` (LetsFG text and JSON), `geo.py` and `data/airports.csv` (airports and distances), `state.py` (state file), `config.py` (config and overrides), `report.py` (Markdown).

## Tests

```bash
cd skills/multi-leg-trip-flight-planner && python3 -m pytest -q tests
```

- `tests/fixtures/letsfg/`: real LetsFG output, with the capture date in the test that uses it. Trim the card and instructions; keep the offer blocks exactly.
- `tests/fixtures/synthetic/`: hand-written output in the LetsFG format. Each file starts with a `SYNTHETIC FIXTURE` line.

When LetsFG changes its format (`ingest` reports "unreadable"), add the new output as a fixture, add a test that fails, then fix `parse_letsfg.py`.

## Changing a rule

1. Change the code and its test. Keep the `@rule` tag on each function that applies the rule.
2. Put each new number in `config.yaml`, with a change-log line.
3. If the rule changes what the model does, change `SKILL.md`.

## Consistency test

`tests/test_consistency.py` checks the references between files: config keys, rule IDs, heuristic IDs, planner commands, file paths, the trip input and state file keys, and the LetsFG tool names. When it fails, fix the file that is wrong (the home of the fact), not the test.
