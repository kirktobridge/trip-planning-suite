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

## Changing an intake item

First decide what will change because of the answer. If nothing will change, do not add the item.

1. Add the item to `intake/form.html`. Give a fixed field an `id` and a `data-key`. Put a detail of each region or event in `lists` in the form's script; it does not need a `data-key`. Make each dropdown `value` exactly what the planner expects. Do not show the default value. If a wrong answer is visible from the answers alone, add a warning to `checks` in the form's script. A check that needs a default, an airport or a calculated date goes in the planner.
2. Make the other changes for the kind of item:

   | Kind | Also change |
   |---|---|
   | `defaults.*` | `config.yaml` (with a change-log line), the code that uses the value, and a test of that code |
   | Trip input key | `TRIP_INPUT_KEYS` in `plib/state.py`, `references/state-schema.md`, the code that uses the key, and a test of that code |
   | Detail of each region or event | `references/state-schema.md`, the code that uses the detail, and a test of that code |
   | `note.*` | `SKILL.md`, only if the model must do something specific with the answer |

3. Run the tests. `tests/test_intake_form.py` finds missing, unknown and unused names. It does not check dropdown values, the details of regions and events, or if the code uses a value correctly.
4. Open the form, complete the new field, and check its line in the copied text.

To remove an item, remove it from the same places.
