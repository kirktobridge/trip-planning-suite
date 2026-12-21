---
name: multi-leg-trip-flight-planner
description: Plan and price multi-leg and open-jaw trips with a flight search tool. Use it for trips with stopovers, gateway cities, or fixed-date events. Find the routing with the best balance of price, travel time, and time at each destination.
---

# Multi-Leg Trip Flight Planner

Use this procedure to find the price of a trip that has many segments. Example: home → stopover city → region A → region B → home.

The goal is the plan that best agrees with all the limits of the user. These limits include price, fixed dates, comfort, leave days, and the appeal of each destination.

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
| Search | One call to the search tool. |
| Result | The data that one search gives. |
| Option | One flight offer in a result. |
| Plan | One full trip: a set of options, one for each segment. |
| Finalist | A plan that stays after Phase 3. |
| Baseline | The price of the best single ticket for the full outbound or full return journey. Use it to compare plans. |
| Estimate | A price from a calendar or date grid, not from a full search. It can be 10–30% wrong. |
| Confirmed price | A price from a full search for an exact date. |
| Hard limit | A limit from the user that a plan must not exceed. Examples: maximum travel hours and maximum connections. |
| Trip fact | Information about the trip that does not change during the work. Examples: fixed dates, the party, priorities, and airport flexibility. |
| Allowance | The number of searches that the tool lets you do. |
| Reserve | The part of the allowance that you keep for changes and retries. |
| Wave | A group of steps that do not depend on each other. Do all the steps in a wave in the same turn. |
| Heuristic | One entry in `references/heuristics.md`, for example S1 or P3. Each heuristic is a hypothesis. Test it. Do not use it as a fact. |

## Reference files

- `references/heuristics.md`: a list of routing and pricing patterns. Each entry gives the conditions for the pattern, a test, and dated examples.
- `references/tool-notes.md`: known behaviors and work methods for each search tool. It has a section for LetsFG only.

## Where the work stops

The work stops and waits at only four points:

1. The answers from the user (Phase 0b).
2. Wave 1 results (Phase 2a).
3. Wave 2 results (Phase 2c).
4. Wave 3 results (Phase 4b).

Do all other steps without a stop.

## Search budget

Divide the allowance as follows:

| Part | Share of the allowance |
|---|---|
| Wave 1: baselines and calendars | Approximately 25% |
| Wave 2: gateways and heuristic tests | Approximately 35% |
| Wave 3: confirmation | Approximately 25% |
| Reserve | Approximately 15% |

Use the reserve only for these two purposes:

- A change from the user during the work. Refer to "Changes during the work".
- One more try of a search that failed (heuristic R3).

If a wave needs more than its share, remove the candidates with the least value. Do not use the Wave 3 share for this.

## Phase 0: Setup and intake

### 0a. Setup

Do these steps in one turn, all at the same time. They do not need answers from the user.

1. Read the memory. Find trip facts and a method to use fewer leave days.
2. Read `references/heuristics.md`.
3. Read the section of `references/tool-notes.md` for your search tool.
4. Load the schemas of the search tool.
5. Get the allowance from the search tool.

### 0b. Intake

Ask all the questions in one message, before the first search. If a structured question tool is available, use it.

Do not ask for information that the memory gives. Show that information in one line and ask the user to correct it if it is wrong.

Ask about these items:

- **Fixed dates:** Ask for fixed events. Examples: a tour, a wedding, a conference, or an agreed travel window. Ask for the buffer days before and after each event.
- **Regions:** Ask for the number of days in each region. Ask for the items that the user must do in each region. These items control which airports are acceptable.
- **Stopovers:** Ask for the acceptable length of a stopover. Ask for the preferred gateway cities. Ask if the user wants a stopover for its own value, or only if it decreases the price. Ask for the hotel budget for each stopover night.
- **Home airports:** Ask if the party will start from a nearby hub, with a positioning flight (heuristic P3).
- **Comfort:** Ask for the maximum travel hours and the maximum number of connections. Ask if separate tickets are acceptable. Ask if arrivals at night or very early in the morning are acceptable.
- **Party and bags:** Ask for the number of travelers. Ask if they need checked bags.
- **Leave:** Ask which days use leave. If the memory has a method to use fewer leave days, use that method.
- **Audience:** Ask if other travelers will see the plan. The answer controls the format of the route map.

### 0c. Save

1. Write the trip facts and hard limits to the memory.
2. If the user cannot answer a question, write your assumption in your reply. Then continue.

## Phase 1: Segment map and search plan

Do not do searches in this phase.

1. Write the trip as a chain of segments:
   `Home → [Gateway out] → Region A (entry / exit airport) → Region B → [Gateway back] → Home`
   - Each arrow is one segment. You can price each segment as a separate one-way ticket.
   - A gateway in brackets is optional. Each gateway has these possible values: no gateway, or one of the candidate cities.
2. Give each segment a date window.
3. Select the entry and exit airport for each region. Use the items that the user must do in each region. Apply the shape heuristics, for example an open jaw (S1).
4. Make a list of the heuristics that apply to this trip. For each heuristic, write the searches that test it.
5. Put each planned search in Wave 1 or Wave 2. Do not keep heuristic tests for Phase 3. Phase 3 has no search budget.
6. Make sure that the search plan agrees with the budget.

## Phase 2: Scan

### Method for each wave

1. Start all the searches in the wave.
2. Get all the results.
3. Save large results to files.
4. Copy only the key fields from each result. Do not load full results into the context.
5. Remove each option that exceeds a hard limit: connections, travel hours, or arrival time.
6. Write down each fact about the service pattern. Examples: the days of the week that a route operates, departures just after midnight, and two airports in one city.
7. Label each calendar price as an estimate.

Do not wait for one search before you start the next search.

### 2a. Wave 1: baselines

- Get the baseline for the outbound journey.
- Get the baseline for the return journey.
- If the party will start from a nearby hub, get the single-ticket price from 2–4 nearby hubs (P3).
- Get calendar prices for each long segment.

### 2b. Decision about gateways

Do not do searches in this step.

1. Compare the baselines with the gateway heuristic (S2). If the baselines are low and the routes are good, use fewer gateways or no gateways. Move the budget that you do not use to the reserve.
2. Select the gateway candidates from the geography of this trip. Do not use a fixed list. Include these airports:
   - The large hubs in the home country.
   - The hubs in other regions that cheap regional airlines use.

### 2c. Wave 2: gateways and heuristic tests

- Search the gateway segments for each candidate.
- Do the heuristic tests from Phase 1. Examples:
  - Both directions of a one-way long-haul segment (P1).
  - A round trip against two one-way tickets (P2).
  - Each departure day of an important regional flight (C1).
- If a fare connects at a carrier hub, add that carrier hub as a candidate gateway (S3). Do this only if the budget lets you.

## Phase 3: Build and rank the plans

Do not do searches in this phase.

1. Make the plans from the options that stay after Phase 2.
2. Add the bag fees to each option before you compare the plans (P4).
3. Add the hotel cost of the stopover nights.
4. Compare all the plans in one table:

   | Plan | Total per person | Flights | Travel hours | Stopover hours | Days per region | Leave days | Risks |

5. Write the risks for each plan. The risks are:
   - Separate tickets.
   - Arrivals at night or very early in the morning.
   - Fares that do not include bags.
   - A change of airport in one city.
   - Long waits between connections.
   - Estimates.
6. Apply the results of the heuristic tests.
7. Remove each plan that exceeds a hard limit.
8. Keep the best 3 or 4 plans. These are the finalists.
9. For each finalist, give the total price for one traveler and for the full party.

## Phase 4: Check and confirm the finalists

### 4a. Feasibility check

Do not do searches in this step.

1. Make sure that each connection between separate tickets is possible. Use the data from Phase 2. Examine these items:
   - The time between the flights (R1).
   - The airports (R2).
   - Departures just after midnight (C2).
2. Remove each finalist that fails.
3. If fewer than two finalists stay, add the next best plan from Phase 3. Do the check on that plan.

### 4b. Wave 3: confirmation

1. For each estimate in the finalists, do a full search for the exact date.
2. Do not show an estimate as a confirmed price. If you cannot get a confirmed price, label the price as an estimate.
3. If a confirmed price changes the order of the finalists, update the table from Phase 3.

## Phase 5: Deliverable

Give these items to the user:

1. **Recommendation:** One or two sentences. Give the plan, the reason, and the most important disadvantage.
2. **Comparison:** A table of the finalists. Include the cost, the flights, the dates and times, the days in each place, and the risks.
3. **Route map:** Give a map if you compare two or more plans. Use the audience answer from Phase 0b:
   - If only the user will see it, show the map in your reply.
   - If other travelers will see it, make an artifact page.
4. **Notes:** Give the fare types and bag rules. Give the estimates. Give the searches that gave no results or incomplete results.
5. **Next step:** Propose one next step: search more dates, watch a price, or book.

Do not book an option until the user gives approval for that specific option.

## Changes during the work

If the user adds a limit, an airport, or a city during the work:

1. Add it to the segment map.
2. Search only the segments that the change affects. Use the reserve.
3. Update the comparison table.
4. Do not start the procedure again.

If the user gives or changes a trip fact, write it to the memory.

## After the plan

For each new pattern or tool behavior that you found, propose an entry for `references/heuristics.md` or `references/tool-notes.md`. Use the format of that file.
