# Trip planning suite

Claude skills for planning and pricing complex trips: multi-leg itineraries, open-jaw routings, stopovers and fixed-date events.

## Skills

| Skill | What it does |
|---|---|
| [`multi-leg-trip-flight-planner`](skills/multi-leg-trip-flight-planner/SKILL.md) | A five-phase process (constraint intake → segment map → broad scan → combinations → verify → deliverable) for finding the cheapest sensible routing across several flight segments. |

## Layout

```
skills/
  <skill-name>/
    SKILL.md              # region-neutral process instructions
    references/
      heuristics.md       # ontology of routing/pricing patterns, with dated examples
      tool-notes.md       # quirks and practices per search tool (e.g. LetsFG)
```

The skill instructions stay general. Anything specific to a region, route, season or tool belongs in `references/`:

- **Heuristics** are hypotheses to test, each with *Pattern / Applies when / Test / Watch for / Observed*. Add dated observations after each trip; drop examples older than about 3 years.
- **Tool notes** get one section per search tool.

## Installing a skill

Zip a skill's folder (with `SKILL.md` at its top level, or inside one folder) as `<skill-name>.skill`, then upload it as a skill in Claude.

```bash
cd skills && zip -r ../multi-leg-trip-flight-planner.skill multi-leg-trip-flight-planner
```

## Ideas for next skills

- Lodging search and comparison across a trip's stops
- Leave- or PTO-minimizing date picker
- Shareable itinerary page builder
