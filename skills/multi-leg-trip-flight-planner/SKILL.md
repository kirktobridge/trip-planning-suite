---
name: multi-leg-trip-flight-planner
description: Plan and price multi-leg and open-jaw trips with a flight search tool. Use it for trips with stopovers, gateway cities, or fixed-date events. Find the routing with the best balance of price, travel time, and time at each destination.
---

# Multi-Leg Trip Flight Planner

Use this procedure to find the price of a trip that has many segments. Example: home → stopover city → region A → region B → home.

The goal is the plan that best agrees with all the limits of the user. These limits include price, fixed dates, comfort, leave days, and the appeal of each destination.

You do the semantic steps and the tool calls. The script `scripts/planner.py` does all the deterministic steps. Do not do a deterministic step yourself. Run the command for it.

## Terms

This file uses each term below with only this meaning.

| Term | Meaning |
|---|---|
| User | The person who asks for the plan. |
| Traveler | One person in the party. The user can be a traveler. |
| Party | All the travelers on the trip. |
| Segment | One flight journey between two places in the trip. A segment can have connections. |
| Connection | A change of aircraft in one segment. |
| Single ticket | One booking for two or more flights. The airline must help the traveler if a flight in the booking is late. |
| Separate tickets | Two or more bookings. No airline must help the traveler if the first flight is late. |
| Gateway | A well-connected city between home and a region. The traveler flies home → gateway and gateway → region on separate tickets. |
| Stopover | One or more nights in a gateway. |
| Nearby hub | A large airport a short flight from home. |
| Positioning flight | A flight on a separate ticket to the start of a long segment. |
| Carrier hub | The home airport of an airline. Cheap fares on that airline often connect there. |
| Open jaw | A trip that enters a region at one airport and leaves from a different airport. |
| Destination airport | The entry airport of the first region (outbound), or the exit airport of the last region (return). |
| Search | One call to the flight search tool. |
| Probe | One call to a search tool that lists places, not flights. |
| Result | The data that one search or probe gives. |
| Option | One flight offer in a result. |
| Route | The options for one part of the trip: outbound, one internal segment, or return. |
| Plan | One full trip: one route for each part of the trip. |
| Finalist | A plan that stays after Phase 3. |
| Baseline | The price of the best single ticket for the full outbound or full return journey that does not exceed a hard limit. |
| Estimate | A price from a calendar, a date grid, or a probe, not from a full search. It can be 10–30% wrong. |
| Confirmed price | A price from a full search for an exact date. |
| Hard limit | A limit that a plan must not exceed. The user gives it, or rule D1 gives it. |
| Trip fact | Information about the trip that does not change during the work. Examples: fixed dates, the party, priorities, and airport flexibility. |
| Allowance | The number of searches that the tool lets you do. |
| Reserve | The part of the allowance that you keep for changes and retries. |
| Wave | A group of searches that do not depend on each other. Start all the searches in a wave in the same turn. |
| Heuristic | One entry in `references/heuristics.md`, for example S1 or P3. Each heuristic is a hypothesis. Do not use it as a fact. |
| Rule | One entry in "Decision rules" below, for example D6. A rule gives the same result each time for the same data. |
| Config | The file `config.yaml`. It holds all the numeric values that the rules use. `config.x.y` is the value of key `y` in section `x`. |
| Trip input | The JSON file that you write with the answers of the user and the segment map. Refer to `references/state-schema.md`. |
| State file | The JSON file that the script reads and writes. Do not edit it. |
| Adjusted cost | The score that rule D11 gives to a plan. A lower adjusted cost is better. |

## Files

- `config.yaml`: all the numeric values for the rules. A value from the user replaces it for this trip.
- `scripts/planner.py`: the commands for the deterministic steps. The rules are in `scripts/plib/`.
- `references/state-schema.md`: the format of the trip input and the state file.
- `references/wave-runner.md`: how to give a search wave to a subagent, and the brief for the subagent.
- `references/heuristics.md`: routing and pricing patterns, with dated examples.
- `references/tool-notes.md`: work methods and known problems for each search tool. It has a section for LetsFG only.

## How to run the commands

Put the state file and the saved results in your scratchpad directory. In the commands below, `P` is:

```bash
python3 <skill directory>/scripts/planner.py --state <scratchpad>/trip.json
```

The script needs Python 3.10 or later and PyYAML.

## Where the work stops

The work stops and waits at only these points:

1. The answers from the user (Phase 0b).
2. Wave 1 results (Phase 2a).
3. Wave 2 results (Phase 2c).
4. Wave 3 results (Phase 4b), only if `confirm` gives Wave 3 calls.

## Phase 0: Setup and intake

### 0a. Setup

Do these steps in one turn, all at the same time:

1. Read the memory. Find trip facts and a method to use fewer leave days.
2. Read `config.yaml` and `references/state-schema.md`.
3. Read `references/heuristics.md`.
4. Read the section of `references/tool-notes.md` for your search tool.
5. Load the schemas of the search tool.
6. Get the allowance from the search tool. Save the answer to `<scratchpad>/allowance.json`.

### 0b. Intake

Ask all the questions in one message, before the first search. If a structured question tool is available, use it.

Do not ask for information that the memory gives. Show that information in one line and ask the user to correct it if it is wrong.

For each item that has a default in `config.defaults`, show the default. Tell the user that you will use the default if they do not answer.

Ask about these items:

- **Fixed dates:** Ask for fixed events. Examples: a tour, a wedding, a conference, or an agreed travel window. Ask for the buffer days before and after each event.
- **Regions:** Ask for the number of days in each region. Ask for the items that the user must do in each region. These items control which airports are acceptable.
- **Stopovers:** Ask for the acceptable length of a stopover. Ask for the preferred gateway cities. Ask if the user wants a stopover for its own value, or only if it decreases the price. Ask for the hotel budget for each traveler for each night.
- **Home airports:** Ask if the party will start from a nearby hub, with a positioning flight (heuristic P3).
- **Comfort:** Ask for the maximum travel hours and the maximum number of connections. Ask if separate tickets are acceptable. Ask if night arrivals are acceptable.
- **Time value:** Ask how much money one hour less of travel is worth to each traveler.
- **Party and bags:** Ask for the number of travelers. Ask if they need checked bags.
- **Leave:** Ask which days use leave. Ask for the number of leave days available. If the memory has a method to use fewer leave days, use that method.
- **Audience:** Ask if other travelers will see the plan. The answer controls the format of the route map.

### 0c. Save

1. Write the trip facts and hard limits to the memory.
2. Continue to Phase 1. The `init` command applies rule D1 and lists the defaults that it used.

## Phase 1: Segment map and trip input

Do not do searches in this phase.

1. Select the entry and exit airport for each region. Use the items that the user must do in each region. Apply the shape heuristics, for example an open jaw (S1).
2. Select the probe areas (`gateway_probe_places`): the continents or regions between home and the regions.
3. Write the trip input. Refer to `references/state-schema.md`. Put each answer from the user that replaces a config value in `user_values`.
4. Run:

   ```bash
   P init --trip <scratchpad>/trip_input.json --allowance <scratchpad>/allowance.json
   P plan
   ```

   `plan` applies D2 (dates), D3 (heuristics) and D4 (waves). It gives the Wave 1 calls.
5. If `plan` reports an unknown airport, add it with `P airport-add CODE LAT LON --city CITYCODE` and run `plan` again.
6. If `plan` reports a problem (for example, an event that the dates cannot meet), tell the user. Ask which limit to change.
7. Write the segment chain in your reply, with the dates from `plan`.

## Phase 2: Scan

### Method for each wave

Give each wave to a subagent. Follow `references/wave-runner.md`. Do not call the search tool in the main conversation: its results are large and fill the context.

The subagent starts all the calls in one turn, saves each result to a file, runs `P ingest` for each, and does the retries (rule D13). Then:

1. Run `P summary --wave N`. Use this output as the result of the wave.
2. If `summary` gives `still_planned` searches, follow step 4 of `references/wave-runner.md`.

`ingest` applies the hard limits, writes the service facts (C1, C2, R2), and labels estimates. `config.search.response_mode` and `config.search.max_results` keep each result small.

### 2a. Wave 1: baselines and probes

Do the calls from `plan`.

### 2b. Decision about gateways

Run `P gateways`. It applies D6 (scan or not), D5 (candidates), and D7 (budget cuts). It gives the Wave 2 calls.

If it reports an unknown airport, add it with `airport-add` and run `gateways` again.

### 2c. Wave 2: gateways and heuristic tests

1. Give Wave 2 to a subagent.
2. Run `P gateways` again. Now it applies D14 (carrier hubs). If it gives more calls, give them to a subagent in the same way.

## Phase 3: Build and rank the plans

Run `P build`. It makes the plans and applies D8 to D12. It prints the comparison table.

If `build` reports that no route agrees with the hard limits, show the removed routes to the user. Ask which limit to change.

## Phase 4: Check and confirm the finalists

1. Run `P confirm`. It makes sure that enough finalists stay (Phase 4a) and gives the Wave 3 calls for prices that are estimates.
2. If there are Wave 3 calls, give them to a subagent, and run `P build` again.
3. Do not show an estimate as a confirmed price.

## Phase 5: Deliverable

1. Run `P report` and `P next`.
2. Give these items to the user:
   1. **Recommendation:** One or two sentences. Give the first finalist, the reason, and the most important disadvantage.
   2. **Comparison:** The finalists table from `report`.
   3. **Route map:** Give a map if you compare two or more plans. If only the user will see it, show the map in your reply. If other travelers will see it, make an artifact page.
   4. **Notes:** The notes from `report`: defaults used, searches with no results, service facts, and estimates. Add the fare types and bag rules.
   5. **Next step:** The step from `next` (rule D15).

Do not book an option until the user gives approval for that specific option.

## Changes during the work

If the user adds a limit, an airport, or a city during the work:

1. Change the trip input.
2. Start a new state file with `init` and `plan`. Ingest again the result files that the change does not affect. Search only the segments that the change affects. Use the reserve.
3. Run `build` again.

If the user gives or changes a trip fact, write it to the memory.

## After the plan

1. For each new pattern or tool behavior that you found, propose an entry for `references/heuristics.md` or `references/tool-notes.md`. Use the format of that file.
2. If a config value gave a bad result on this trip, propose a new value. Give the key, the old value, the new value, and the reason. If the user agrees, change `config.yaml` and add a line to its change log.
3. If LetsFG changed its output format, `ingest` reports "unreadable". Save the new output as a fixture in `tests/fixtures/letsfg/` and fix the parser.

---

## Decision rules

The code is the specification of each rule. The table gives the command that applies the rule and the code that holds it. All numeric values are in `config.yaml`.

| Rule | What it decides | Command | Code |
|---|---|---|---|
| D1 | Defaults for items that the user did not answer | `init` | `rules.d1_limits` |
| D2 | The date window of each segment | `plan` | `rules.d2_segments` |
| D3 | The heuristics that apply | `plan` | `rules.d3_heuristics` |
| D4 | The wave of each search | `plan`, `gateways` | `rules.d4_wave1`, `rules.plan_wave2` |
| D5 | The gateway candidates, in order | `gateways` | `rules.d5_candidates` |
| D6 | Whether to do the gateway scan | `gateways` | `rules.d6_gateway_scan` |
| D7 | Which searches to cut when a wave is over budget | `gateways`, `confirm` | `rules.d7_cut` |
| D8 | Risk flags and connection limits | `ingest`, `build` | `rules.option_filters`, `build.option_flags`, `build._junction` |
| D9 | Two airports in one city, and the transfer | `ingest`, `build` | `rules.same_city`, `build._junction` |
| D10 | Unknown bag fees | `build` | `build.bag_fee` |
| D11 | The adjusted cost | `build` | `build.partial_cost`, `build.build_plans` |
| D12 | The order of the plans and the finalists | `build`, `confirm` | `build.d12_order`, `build.d12_finalists` |
| D13 | Searches with no options | `ingest` | `rules.d13_retry` |
| D14 | Carrier hubs as gateways | `gateways` (second run) | `rules.d14_carrier_hubs` |
| D15 | The next step | `next` | `build.d15_next_step` |

### Steps that the script does not do

- **P2 (round trip against two one-way tickets):** The script does not compare a round trip. If the outbound and return use the same gateway, do one round-trip search yourself and compare it with the two one-way tickets in the table.
- **C1 (day tests):** The script reports days with no calendar price. It does not search each day separately.
- **S1 (open jaw) and airport selection:** These are semantic. You select the airports in Phase 1.
