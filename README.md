# Trip planning suite

Claude skills for planning and pricing complex trips: multi-leg itineraries, open-jaw routings, stopovers and fixed-date events.

## Skills

| Skill | What it does |
|---|---|
| [`multi-leg-trip-flight-planner`](skills/multi-leg-trip-flight-planner/SKILL.md) | A phased process (intake → segment map → scan in waves → build and rank plans → confirm → deliverable) for finding the best routing across several flight segments. The model does the semantic steps and the tool calls; `scripts/planner.py` does every deterministic rule. |

## Layout

```
skills/
  <skill-name>/
    SKILL.md              # region-neutral process instructions
    config.yaml           # every tunable threshold, with a change log
    scripts/              # deterministic rules as code (planner.py CLI + plib/)
    tests/                # pytest suite; fixtures/letsfg holds real tool output
    references/
      heuristics.md       # ontology of routing/pricing patterns, with dated examples
      tool-notes.md       # quirks and practices per search tool (e.g. LetsFG)
      state-schema.md     # trip input and state file formats
```

Run the tests with:

```bash
cd skills/multi-leg-trip-flight-planner && python3 -m pytest -q tests
```

The skill instructions stay general. Anything specific to a region, route, season or tool belongs in `references/`:

- **Heuristics** are hypotheses to test, each with *Pattern / Applies when / Test / Watch for / Observed*. Add dated observations after each trip; drop examples older than about 3 years.
- **Tool notes** get one section per search tool.

## Installing a skill

Zip a skill's folder (with `SKILL.md` at its top level, or inside one folder) as `<skill-name>.skill`, then upload it as a skill in Claude.

```bash
cd skills && zip -r ../multi-leg-trip-flight-planner.skill multi-leg-trip-flight-planner -x '*/__pycache__/*' '*/.pytest_cache/*'
```

## Ideas for next skills

- Lodging search and comparison across a trip's stops
- Leave- or PTO-minimizing date picker
- Shareable itinerary page builder
