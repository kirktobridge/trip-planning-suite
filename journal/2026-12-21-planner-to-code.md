# 2026-12-21: From prose procedure to tested planner

The multi-leg planner skill went from a prose procedure to a tested Python core driven by a short procedure. This entry records what changed and why. The facts themselves live in the files it links to.

Commits `7da2633` to `219fbc4` on `claude/practical-keller-szu2ew`, all merged to `main` (fast-forward).

## How it went

1. **Broke the procedure into atomic steps** and classified each one: elicit, consult, plan, query, compute, decide, validate, record, present, gate. The analysis showed that questions were asked up front, searches came late, and several decisions had no rule behind them.
2. **Reordered the steps into waves** (`7da2633`): read memory and references before asking, plan the heuristic searches into the scan, decide on the gateway scan only after seeing the baselines, and check connections before spending searches on confirming prices. That leaves four points where the work waits: the user's answers and three search waves.
3. **Rewrote the docs in ASD-STE100-style English** with a Terms table (`2032051`, `5c6246c`).
4. **Split the steps into deterministic and semantic** ones, then gave each semantic step a threshold where one made sense. These became decision rules D1–D15 (`20c20f9`).
5. **Moved every value into `config.yaml`** (`d36afe3`). The values are untested first defaults, and the file has a change log.
6. **Moved the deterministic rules into code** (`d882bb2`): `scripts/planner.py`, tested against real LetsFG output captured that day.
7. **Cut the context cost of searching** (`337fe0c`): each wave now runs in a subagent, and results use summary mode.
8. **Evaluated other ways to reach LetsFG** (`8953cfc`) and kept the MCP.
9. **Restructured the docs so each fact has one home** (`1b1dc44`, `3fd66a1`): added `CLAUDE.md`, and split the LetsFG notes into facts (`behavior.md`) and strategy (`usage.md`).
10. **Tested the wave subagent live** with the new `usage.md` (`219fbc4`).

## Decisions and why

- **The model makes the tool calls; the code applies the rules.** Only the model can call the MCP tools. The rules are deterministic, so code makes them repeatable and testable. Rule-to-code map: `python3 scripts/planner.py rules`.
- **Search through the MCP, with one subagent per wave.** Each LetsFG result carries a large block of fixed instructions, and the subagent keeps it out of the main conversation. The CLI is allowed but much slower, and LetsFG says not to call its website routes directly. Details and reasons: `references/tools/letsfg/usage.md`, "Access route".
- **Summary mode by default.** It makes results smaller, but separate-ticket times have to be inferred. The trade-off is noted at `config.search.response_mode`.
- **Probe for gateways with `explore_destinations`.** `find_deals` only lists deals for the coming weekend (`behavior.md`, "Probes").
- **No cross-file consistency test.** The doc layout may change soon. The `@rule` tags and the trip-input key check stay, because they live in the code.
- **Keep `config.search.cost_per_probe` at 1.** Only one run so far suggests that probes are free.

## Found along the way

- **The parser missed party-of-two prices.** LetsFG writes prices differently for more than one traveler. The first live subagent run found this, and the parser was fixed. The format is described in `behavior.md`, "Known problems".
- **The probes miss some cheap gateways.** Bucharest was missing from the Amman probe even though it has cheap fares (`behavior.md`, "Probes").
- **Search costs are not yet clear.** One early run used more credits than LetsFG's published costs suggest; a later run suggested the probe cost nothing (`behavior.md`, "Allowance").

## Open

- **The scripts don't compare round trips with two one-ways (P2) or search day by day (C1).** `SKILL.md`, "Steps that the script does not do", says what the model does instead.
- **None of the config values has been tested on a real trip.** Each one is a first guess.
- **The airport list is hand-written, with about 115 airports.** The host for the full dataset is blocked in the cloud environment.
- **Two fixtures are synthetic**, because LetsFG had no real results for those routes.
- **The doc layout may change soon.**
