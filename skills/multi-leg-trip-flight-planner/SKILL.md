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
| Destination airport | The entry airport of the first region (outbound), or the exit airport of the last region (return). |
| Search | One call to the search tool. |
| Probe | One call to a search tool that lists places, not flights. Example: the best-value places from one airport. |
| Result | The data that one search or probe gives. |
| Option | One flight offer in a result. |
| Plan | One full trip: a set of options, one for each segment. |
| Finalist | A plan that stays after Phase 3. |
| Baseline | The price of the best single ticket for the full outbound or full return journey that does not exceed a hard limit. Use it to compare plans. |
| Estimate | A price from a calendar, a date grid, or a probe, not from a full search. It can be 10–30% wrong. |
| Confirmed price | A price from a full search for an exact date. |
| Hard limit | A limit that a plan must not exceed. The user gives it, or rule D1 gives it. |
| Trip fact | Information about the trip that does not change during the work. Examples: fixed dates, the party, priorities, and airport flexibility. |
| Allowance | The number of searches that the tool lets you do. |
| Reserve | The part of the allowance that you keep for changes and retries. |
| Wave | A group of steps that do not depend on each other. Do all the steps in a wave in the same turn. |
| Heuristic | One entry in `references/heuristics.md`, for example S1 or P3. Each heuristic is a hypothesis. Test it. Do not use it as a fact. |
| Rule | One entry in "Decision rules" below, for example D6. A rule gives the same result each time for the same data. |
| Config | The file `config.yaml`. It holds all the numeric values that the rules use. `config.x.y` is the value of key `y` in section `x`. |
| Distance | The great-circle distance between two airports, in km. |
| Travel hours | For one direction: the time from the departure of the first flight to the arrival of the last flight, minus the time in stopovers. |
| Adjusted cost | The score that rule D11 gives to a plan. A lower adjusted cost is better. |
| Night arrival | An arrival from `config.times.night_arrival_start` to `config.times.night_arrival_end`, local time. |
| Long layover | A connection on a single ticket that is longer than `config.times.long_layover_hours`. |

## Files

- `config.yaml`: all the numeric values for the rules. If a value from the user is different, use the value from the user for this trip. Do not write config values into this file.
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

Divide the allowance with the shares in `config.budget`:

| Part | Config key |
|---|---|
| Wave 1: baselines, calendars, and gateway probes | `wave1_share` |
| Wave 2: gateways and heuristic tests | `wave2_share` |
| Wave 3: confirmation | `wave3_share` |
| Reserve | `reserve_share` |

Use the reserve only for these two purposes:

- A change from the user during the work. Refer to "Changes during the work".
- One more try of a search that failed (rule D13).

If a wave needs more than its share, use rule D7. Do not use the Wave 3 share for this.

## Phase 0: Setup and intake

### 0a. Setup

Do these steps in one turn, all at the same time. They do not need answers from the user.

1. Read the memory. Find trip facts and a method to use fewer leave days.
2. Read `config.yaml`.
3. Read `references/heuristics.md`.
4. Read the section of `references/tool-notes.md` for your search tool.
5. Load the schemas of the search tool.
6. Get the allowance from the search tool.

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

1. For each item that the user did not answer, use the default from rule D1. Write each default in your reply as an assumption.
2. Write the trip facts and hard limits to the memory.

## Phase 1: Segment map and search plan

Do not do searches in this phase.

1. Write the trip as a chain of segments:
   `Home → [Gateway out] → Region A (entry / exit airport) → Region B → [Gateway back] → Home`
   - Each arrow is one segment. You can price each segment as a separate one-way ticket.
   - A gateway in brackets is optional. Each gateway has these possible values: no gateway, or one of the candidate cities.
2. Give each segment a date window. Use rule D2.
3. Select the entry and exit airport for each region. Use the items that the user must do in each region. Apply the shape heuristics, for example an open jaw (S1).
4. Make a list of the heuristics that apply to this trip. Use rule D3. For each heuristic, write the searches that test it.
5. Put each planned search and probe in Wave 1 or Wave 2. Use rule D4. Do not keep heuristic tests for Phase 3. Phase 3 has no search budget.
6. Make sure that the search plan agrees with the budget. If it does not agree, use rule D7.

## Phase 2: Scan

### Method for each wave

1. Start all the searches and probes in the wave.
2. Get all the results.
3. Save large results to files.
4. Copy only the key fields from each result. Do not load full results into the context.
5. If a search gives no options, use rule D13.
6. Remove each option that exceeds a hard limit.
7. Write down each fact about the service pattern:
   - A day in a date window that has no calendar price. This shows a route that does not fly every day (C1).
   - A departure from 00:00 to `config.times.midnight_departure_end` (C2).
   - Two airports in one city (rule D9).
8. Label each calendar price and probe price as an estimate.

Do not wait for one search before you start the next search.

### 2a. Wave 1: baselines and probes

- Get the baseline for the outbound journey.
- Get the baseline for the return journey.
- If the party will start from a nearby hub, get the single-ticket price from `config.nearby_hubs.min_count` to `config.nearby_hubs.max_count` nearby hubs (P3).
- Get calendar prices for each long segment.
- If `config.gateways.probe_deals` is true, do the gateway probes in rule D5.

### 2b. Decision about gateways

Do not do searches in this step.

1. Use rule D6 to decide if you do the gateway scan. If you do not do it, move the gateway budget to the reserve.
2. Make the list of gateway candidates. Use rule D5.

### 2c. Wave 2: gateways and heuristic tests

- Search the gateway segments for each candidate.
- Do the heuristic tests from Phase 1. Examples:
  - Both directions of a one-way long-haul segment (P1).
  - A round trip against two one-way tickets (P2).
  - Each departure day of an important regional flight (C1).
- Use rule D14 to decide if you add a carrier hub as a gateway (S3).

## Phase 3: Build and rank the plans

Do not do searches in this phase.

1. Make the plans from the options that stay after Phase 2.
2. Add the bag fees to each option (P4). If a result does not give the bag fee, use rule D10.
3. Add the hotel cost of the stopover nights.
4. Compare all the plans in one table:

   | Plan | Total per traveler | Adjusted cost | Flights | Travel hours | Stopover hours | Days per region | Leave days | Risks |

5. Write the risks for each plan. Use rule D8.
6. Remove each plan that exceeds a hard limit.
7. Calculate the adjusted cost of each plan. Use rule D11.
8. Select the finalists. Use rule D12.
9. For each finalist, give the total price for one traveler and for the full party.

## Phase 4: Check and confirm the finalists

### 4a. Feasibility check

Do not do searches in this step.

1. Make sure that each connection between separate tickets is possible. Use the data from Phase 2 and rule D8.
2. Remove each finalist that fails.
3. If fewer than `config.ranking.min_finalists` finalists stay, add the next plan in the order from rule D12. Do the check on that plan.

### 4b. Wave 3: confirmation

1. For each estimate in the finalists, do a full search for the exact date.
2. Do not show an estimate as a confirmed price. If you cannot get a confirmed price, label the price as an estimate.
3. Calculate the adjusted cost again with the confirmed prices (rule D11). Put the finalists in order again (rule D12).

## Phase 5: Deliverable

Give these items to the user:

1. **Recommendation:** One or two sentences. Give the first finalist, the reason, and the most important disadvantage.
2. **Comparison:** A table of the finalists. Include the cost, the adjusted cost, the flights, the dates and times, the days in each place, and the risks.
3. **Route map:** Give a map if you compare two or more plans. Use the audience answer from Phase 0b:
   - If only the user will see it, show the map in your reply.
   - If other travelers will see it, make an artifact page.
4. **Notes:** Give the fare types and bag rules. Give the estimates. Give the defaults from rule D1 that you used. Give the searches that gave no results or incomplete results.
5. **Next step:** Propose one next step. Use rule D15.

Do not book an option until the user gives approval for that specific option.

## Changes during the work

If the user adds a limit, an airport, or a city during the work:

1. Add it to the segment map.
2. Search only the segments that the change affects. Use the reserve.
3. Update the comparison table.
4. Do not start the procedure again.

If the user gives or changes a trip fact, write it to the memory.

## After the plan

1. For each new pattern or tool behavior that you found, propose an entry for `references/heuristics.md` or `references/tool-notes.md`. Use the format of that file.
2. If a config value gave a bad result on this trip, propose a new value. Give the key, the old value, the new value, and the reason. If the user agrees, change `config.yaml` and add a line to its change log.

---

## Decision rules

Each rule gives the same result each time for the same data. The rules get all their numeric values from `config.yaml`. If the user gives a different value, use the value from the user.

### D1. Defaults for items that the user did not answer

Use the value in `config.defaults` for each item that the user did not answer.

If `config.defaults.leave_days_available` is null, there is no limit. Report the leave days of each plan.

### D2. Date windows

1. For a fixed event, the arrival segment must arrive on or before (event start − buffer before the event).
2. Search the arrival segment on `config.dates.arrival_search_days` days: the last acceptable day, and the days before it (C3).
3. For a region, the next segment leaves on (arrival date + days in the region).
4. If the user gives a travel window, each segment must be inside that window.

### D3. Heuristic triggers

Apply a heuristic if its trigger is true.

| Heuristic | Trigger |
|---|---|
| S1 Open jaw | The region has two candidate airports with a distance of more than `config.triggers.open_jaw_min_km` between them. |
| S2 Gateway | Rule D6 is true. |
| S3 Carrier hub | Rule D14 is true. |
| P1 Direction | The trip has a one-way segment with a distance of more than `config.triggers.long_haul_min_km`. |
| P2 Round trip | The outbound and return use the same gateway. |
| P3 Nearby hub | The user accepts a nearby hub. |
| P4 Bags | The party needs one or more checked bags. |
| P5 Estimates | Always. |
| C1 Days | A date window has a day with no calendar price, or a plan needs one regional flight. |
| C2 Midnight | An option leaves from 00:00 to `config.times.midnight_departure_end`. |
| C3 Buffer | The trip has a fixed event. |
| R1 Separate tickets | A plan has separate tickets. |
| R2 Airport change | Rule D9 finds two airports in one city. |
| R3 Gaps | A search gives no options. |

### D4. Wave for each search

| Search or probe | Wave |
|---|---|
| Baselines, outbound and return | 1 |
| Nearby hub fares (P3) | 1 |
| Calendar prices for long segments | 1 |
| Gateway probes (D5 step 1) | 1 |
| Gateway segments (S2, S3) | 2 |
| Direction tests (P1), round-trip tests (P2), day tests (C1) | 2 |
| Exact-date searches for estimates in finalists | 3 |

### D5. Gateway candidates

Wave 1 (probes):

1. If `config.gateways.probe_deals` is true, do one probe for each destination airport. The probe lists the best-value places that you can fly to from the destination airport in the travel month. For LetsFG, refer to `references/tool-notes.md`. Keep the first `config.gateways.probe_max_results` places.

   Cheap regional airlines fly to these places from the destination airport. The same routes usually operate in the other direction too. Wave 2 tests this.

Step 2b (no searches):

2. Make a list of airports from these sources, in this order:
   1. The preferred gateway cities from the user.
   2. The airports that are in the probe results and also in source 4. Put them in order of probe price, lowest first.
   3. The other airports in the probe results. Put them in order of probe price, lowest first.
   4. The other connection airports in the `config.gateways.baseline_options_scanned` cheapest Wave 1 options. Put them in order of how many options use them, most first.
3. Remove each airport where (distance gateway → destination airport) ÷ (distance home → destination airport) is more than `config.gateways.max_distance_ratio`.
4. Remove the home airport, the nearby hubs, and the destination airports.
5. Remove duplicates. Keep the first position of each airport.
6. Keep the first N airports. N = (Wave 2 gateway budget) ÷ `config.gateways.searches_per_gateway`, rounded down.

### D6. Gateway scan

Do the gateway scan if one or more of these conditions is true:

- The user wants a stopover for its own value.
- No baseline option agrees with the hard limits.
- The baseline is more than `config.gateways.scan_price_per_km` for each km of the distance home → destination airport.

If no condition is true, do not do the gateway scan.

### D7. Budget cuts

If the searches in a wave need more than its share:

1. Remove gateway candidates from the end of the D5 list.
2. Then remove day tests (C1) for segments that are not on a fixed date.
3. Then remove direction tests (P1).
4. Do not remove baselines, gateway probes, or confirmation searches.

### D8. Risk flags and connection limits

| Condition | Result |
|---|---|
| Separate-ticket connection shorter than `config.connections.separate_min_hours` | Remove the plan. |
| Separate-ticket connection with an airport change (D9), shorter than `config.connections.separate_min_hours_airport_change` | Remove the plan. |
| Separate-ticket connection from `config.connections.separate_min_hours` to `config.connections.separate_safe_hours` | Risk flag: "separate tickets, short buffer". |
| Separate-ticket connection longer than `config.connections.separate_safe_hours`, or a night between flights | No flag. |
| Night arrival | Risk flag. If the user does not accept night arrivals, remove the plan. |
| Long layover | Risk flag. |
| Departure from 00:00 to `config.times.midnight_departure_end` | Risk flag. Give the date on the ticket and the night that the flight leaves (C2). |
| Fare does not include the needed bags | Risk flag. |
| Airport change in one city | Risk flag. Add the transfer from rule D9. |
| Price is an estimate | Risk flag. |

### D9. Two airports in one city

1. Two airports are in one city if the search tool gives them the same city code, or if the distance between them is less than `config.airports.same_city_max_km`.
2. If a plan arrives at one of these airports and leaves from the other, add a transfer: `config.airports.transfer_hours` and `config.airports.transfer_cost_per_traveler` for each traveler.

### D10. Unknown bag fees

If a result does not give the bag fee, add `config.bags.unknown_fee_per_bag_per_segment` for each checked bag for each segment. Label the fee as an estimate.

### D11. Adjusted cost

Calculate the adjusted cost for one traveler:

```
adjusted cost =
    price of all flights
  + bag fees (P4, D10)
  + stopover hotel nights × hotel budget
  + transfers between airports (D9)
  + time value × (travel hours − travel hours of the fastest plan)
  + config.score.penalty_short_buffer   × (number of "short buffer" flags)
  + config.score.penalty_night_arrival  × (number of night arrivals)
  + config.score.estimate_uncertainty   × (total of the prices that are estimates)
```

If the user wants a stopover for its own value, do not add the hotel cost for stopover nights up to the stopover length that the user wants.

### D12. Order and finalists

1. Put the plans in order of adjusted cost, lowest first.
2. If two plans have adjusted costs within `config.ranking.tie_ratio` of each other, put them in this order:
   1. Fewer separate tickets first.
   2. Then fewer travel hours first.
   3. Then lower price first.
3. Keep the first `config.ranking.finalists` plans as finalists.
4. Add the next plan if its adjusted cost is within `config.ranking.extra_finalist_ratio` of the first plan.

### D13. Searches with no options

1. If a search gives no options, do it again with the reserve, up to `config.retry.max_retries` times. Make one change each time:
   - If you used a city code, use the main airport code (`references/tool-notes.md`).
   - If you used an airport code, move the date by `config.retry.date_shift_days`.
2. If all tries give no options, report the route as a gap (R3).

### D14. Add a carrier hub

Add a carrier hub as a gateway candidate if both conditions are true:

- The hub is a connection airport in one of the `config.carrier_hub.top_options` cheapest options of a gateway → destination segment.
- The Wave 2 budget that stays is `config.carrier_hub.min_searches_left` searches or more.

### D15. Next step

Use the first row that is true:

| Condition | Next step |
|---|---|
| A finalist has an estimate that you could not confirm | Confirm the price with more searches. |
| The first two finalists have adjusted costs within `config.next_step.close_ratio` | Search more dates for the first two finalists. |
| The first departure is more than `config.next_step.watch_min_days` days from today | Watch the price of the first finalist. |
| All other cases | Ask the user if they want to book the first finalist. |
