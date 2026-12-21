# Trip planning suite

Claude skills for planning and pricing complex trips: multi-leg itineraries, open-jaw routings, stopovers and fixed-date events.

## Skills

| Skill | What it does |
|---|---|
| [`multi-leg-trip-flight-planner`](skills/multi-leg-trip-flight-planner/SKILL.md) | A phased process (intake → segment map → scan in waves → build and rank plans → confirm → deliverable) for finding the best routing across several flight segments. The model does the semantic steps and the tool calls; `scripts/planner.py` does every deterministic rule. |

## Layout

```
skills/<skill-name>/
  SKILL.md       # the procedure (its "Files" section lists the rest)
  config.yaml    # tunable values
  scripts/       # deterministic rules as code
  references/    # loaded on demand: tool notes, heuristics, formats
  tests/
```

Working on this repo: read [`CLAUDE.md`](CLAUDE.md).

## Installing a skill

Zip a skill's folder (with `SKILL.md` at its top level, or inside one folder) as `<skill-name>.skill`, then upload it as a skill in Claude.

```bash
cd skills && zip -r ../multi-leg-trip-flight-planner.skill multi-leg-trip-flight-planner -x '*/__pycache__/*' '*/.pytest_cache/*'
```

## Ideas for next skills

- Lodging search and comparison across a trip's stops
- Leave- or PTO-minimizing date picker
- Shareable itinerary page builder
