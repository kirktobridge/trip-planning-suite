---
name: multi-leg-trip-flight-planner
description: Plan and price multi-leg and open-jaw trips with a flight search tool. Use it for trips with stopovers, gateway cities, or fixed-date events. Find the routing with the best balance of price, travel time, and time at each destination.
---

# Multi-Leg Trip Flight Planner

Use this procedure to price trips that have several segments. An example is: home → stopover city → region A → region B → home.

The goal is the routing that best satisfies all the user's constraints. Constraints include price, fixed dates, comfort limits, leave balances for each traveler, and destination appeal.

The procedure runs in waves. A wave is a group of steps that do not depend on each other. Run all steps in a wave in the same turn. The work stops and waits at only four points: the user's answers, and three search waves.

## Reference Files

- `references/heuristics.md`: a catalog of routing and pricing patterns. Each entry gives the conditions for the pattern, a test for it, and dated real-world examples. Each entry is a hypothesis. Test it. Do not use it as a fact about a route.
- `references/tool-notes.md`: known behaviors and work methods for specific search tools. Currently, it has a section for LetsFG only.

## Search budget

Split the tool's search allowance across the waves:

| Wave | Share |
|---|---|
| Wave 1: baselines and calendars | about 25% |
| Wave 2: gateways and heuristic tests | about 35% |
| Wave 3: verification | about 25% |
| Reserve | about 15% |

Spend the reserve only for these purposes:
- A change from the user during the work (see "Throughout").
- One retry of a search that failed (heuristic R3).

If a wave will exceed its share, cut its lowest-value candidates first. Do not take the excess from the verification share.

## Phase 0: Setup and intake

### 0a. Setup (one turn, all in parallel; no user input needed)

- Read memory for trip facts and for a method to use fewer leave days.
- Read `heuristics.md`.
- Read the section of `tool-notes.md` for the search tool that you use.
- Load the search tool's schemas.
- Get the tool's search allowance.

### 0b. Intake (one round)

Ask all questions in one round, before you do a search. If a structured question tool is available, use it. Do not ask for facts that memory already gives. Confirm those facts in one line instead.

- **Hard dates:** Ask for fixed events, for example a tour, a wedding, a conference, or an agreed travel window. Ask for buffer days before or after these events.
- **Ground segments:** Ask how many days the user wants in each region. Ask for the must-do items in each region. The must-do items decide which airports are acceptable.
- **Stopovers:** Ask for the acceptable stopover length and any preferred cities. Ask if the user wants the stopover for its own value, or only if it decreases the price. Ask for a hotel budget per stopover night.
- **Home airports:** Ask if the user will start from a nearby hub with a separate positioning flight (heuristic P3).
- **Comfort limits:** Ask for the maximum total travel hours and the maximum number of connections. Ask if separate tickets are acceptable. Ask if overnight or very early arrivals are acceptable.
- **Party and bags:** Ask how many people travel. Ask if they need checked bags.
- **Work or calendar constraints:** Ask which days use leave. If memory contains a method to use fewer leave days, apply that method.
- **Audience:** Ask if other travelers will see the plan. The answer decides the format of the route map.

### 0c. Save

- Write the durable trip facts to memory: fixed dates, the party, priorities, airport flexibility, and comfort limits.
- If the user cannot answer a question, state your assumption. Then continue.

## Phase 1: Segment map and search plan

Write the trip as a chain of segments. Give each segment a date window:
`Home → [Gateway out] → Region A (entry / exit airport) → Region B → [Gateway back] → Home`

- Each arrow is one segment. You can price each segment as a separate one-way ticket.
- Gateways in brackets are optional. Each gateway is a variable: no gateway, or one of N candidate cities.
- Select the entry and exit airport for each region from the must-do items. Apply the shape heuristics, for example open-jaw entry and exit (S1).
- List each heuristic that applies to this trip. For each one, write the searches that test it. These searches go into Wave 1 or Wave 2. Do not leave heuristic tests for Phase 3, because Phase 3 has no search budget.
- Assign each planned search to a wave. Check that the plan fits the budget.

## Phase 2: Scan

For each wave, use this pattern: start all searches, then collect all results, then extract the key fields. Do not wait for one search before you start the next.

- Save large results to files. Extract only the key fields. Do not load full result sets into context.
- When you extract a result, remove each option that exceeds a Phase 0 limit: connections, travel hours, or arrival times.
- When you find facts about the service pattern, record them. Examples are the days of the week that a route operates, departures just after midnight, and two airports in one city that need a transfer.
- If the tool gives date-window or calendar prices, label them as estimates.

### 2a. Wave 1: baselines

- Get the single-ticket price for the full outbound journey and for the full return journey.
- If the user accepts a nearby hub, get the single-ticket price from 2–4 nearby hubs (P3).
- Get calendar prices for each long segment.

### 2b. Decide the gateway scan (no searches)

- Compare the baselines with the gateway pattern (S2). If the single-ticket fares are already low and the routings are good, scan fewer gateways or none. Move the unused budget to the reserve.
- Select the gateway candidates from the geography of this trip. Include the major hubs in the home country. Also include hubs in other regions that cheap regional airlines serve. Do not use a fixed list.

### 2c. Wave 2: gateways and heuristic tests

- Search the gateway legs for each candidate.
- Run the heuristic tests from the Phase 1 plan. Examples: both directions of a one-way long-haul leg (P1), a round trip against two one-ways (P2), and each departure day of a key regional flight (C1).
- If a fare connects through a carrier hub, add that hub as a candidate stopover (S3) when the budget allows.

## Phase 3: Build and rank combinations (no searches)

Make each candidate plan from the options that remain. Compare all plans in one table:

| Plan | Total per person | Flights | Travel hours | Stopover hours | Days per region | Leave days | Risks |

- Risks include:
  - Separate tickets, which do not protect the connection
  - Arrivals at night or very early in the morning
  - Fares that do not include bags
  - Airport changes in one city
  - Long layovers
  - Figures that are still estimates
- Apply the results of the heuristic tests. Add bag fees before you rank (P4). Add stopover hotel nights.
- Remove each plan that exceeds a Phase 0 limit. Keep the best 3–4 plans. For each plan, give the total trip price per person and for the full party.

## Phase 4: Check and verify the finalists

### 4a. Check feasibility (no searches)

- Make sure that each connection between separate tickets is possible. Use the data from the scan. Check the connection time, the airports, and departures just after midnight (R1, R2, C2).
- Remove each plan that fails. If fewer than two plans remain, add the next plan from Phase 3.

### 4b. Wave 3: verify

- For each segment in the remaining plans that has only an estimated price, run a full search for the exact dates.
- Do not show an estimate as a price. If you cannot verify a price, label it as an estimate.
- If a verified price changes the ranking, update the Phase 3 table.

## Phase 5: Deliverable

Give these items:

- A recommendation in one or two sentences. State the plan, the reason, and the main trade-off.
- A comparison of the finalists. Include cost, flights, dates and times, days in each place, and risks.
- A route map if you compare several plans. Use the audience answer from Phase 0: show the map inline for a quick review, or make an artifact page if other travelers will see it.
- Notes: fare types and bag rules, flagged estimates, and searches that gave no results or incomplete results.
- One proposed next step: verify more dates, watch a price, or book. Do not book an offer until the user explicitly approves that specific offer.

## Throughout

- If the user adds a constraint, airport, or city during the work, add it to the segment map. Search only the segments that it changes, from the reserve. Update the comparison table. Do not start again.
- When the user states or changes a durable trip fact, write it to memory.

## After the plan

Propose additions to `heuristics.md` or `tool-notes.md` for each new pattern or tool behavior. Use the format of each file.
