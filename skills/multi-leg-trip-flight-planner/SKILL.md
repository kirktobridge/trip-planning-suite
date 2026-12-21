---
name: multi-leg-trip-flight-planner
description: Plan and price multi-leg and open-jaw trips with a flight search tool. Use it for trips with stopovers, gateway cities, or fixed-date events. Find the routing with the best balance of price, travel time, and time at each destination.
---

# Multi-Leg Trip Flight Planner

Use this procedure to price trips that have several segments. An example is: home → stopover city → region A → region B → home.

The goal is the routing that best satisfies all the user's constraints. Constraints include price, fixed dates, comfort limits, leave balances for each traveler, and destination appeal.

## Reference Files

- `references/heuristics.md`: a catalog of routing and pricing patterns. Each entry gives the conditions for the pattern, a test for it, and dated real-world examples. Read this file during Phases 1 and 3. Each entry is a hypothesis. Test it. Do not use it as a fact about a route.
- `references/tool-notes.md`: known behaviors and work methods for specific search tools. Currently, it has a section for LetsFG only. Before Phase 2, read the section for the tool that you use.

## Phase 0: Constraint intake

Ask all questions in one round, before you do a search. If a structured question tool is available, use it.

- **Hard dates:** Ask for fixed events, for example a tour, a wedding, a conference, or an agreed travel window. Ask for buffer days before or after these events.
- **Ground segments:** Ask how many days the user wants in each region. Ask for the must-do items in each region. The must-do items decide which airports are acceptable. Thus, ask what the user wants to see before you select the main airport.
- **Stopovers:** Ask for the acceptable stopover length and any preferred cities. Ask if the user wants the stopover for its own value, or only if it decreases the price.
- **Comfort limits:** Ask for the maximum total travel hours and the maximum number of connections. Ask if separate tickets are acceptable. Ask if overnight or very early arrivals are acceptable.
- **Party and bags:** Ask how many people travel. Ask if they need checked bags.
- **Work or calendar constraints:** Ask which days use leave. If memory contains a method to use fewer leave days, apply that method.

If the user cannot answer, state your assumptions. Then continue.

## Phase 1: Segment map

Write the trip as a chain of segments. Give each segment a date window:
`Home → [Gateway out] → Region A (entry / exit airport) → Region B → [Gateway back] → Home`

- Each arrow is one segment. You can price each segment as a separate one-way ticket.
- Gateways in brackets are optional. Each gateway is a variable: no gateway, or one of N candidate cities.
- Read `heuristics.md` for patterns that change the structure of the map. Examples are open-jaw entry and exit, and positioning flights.

## Phase 2: Broad scan

- First, get the search allowance of the tool. Then plan the scan to stay in that allowance. Use approximately 60% for the broad scan, 25% for verification, and 15% as a reserve.
- For each long segment, scan many candidate origins or destinations. Include the major hubs in the home country. Also include hubs in other regions that cheap regional airlines serve. Select the candidates from the geography of this trip. Do not use a fixed list.
- Get the single-ticket price for the full outbound journey and for the full return journey. Use these prices as the baseline for comparison.
- If the tool gives date-window or calendar prices, use them. These prices are estimates. Label them as estimates.
- Run independent searches in parallel. Save large results to files. Extract only the key fields. Do not load full result sets into context.
- When you find facts about the service pattern, record them. Examples are the days of the week that a route operates, departures just after midnight, and two airports in one city that need a transfer.

## Phase 3: Build and rank combinations

Make each candidate plan from its segments. Compare all plans in one table:

| Plan | Total per person | Flights | Travel hours | Stopover hours | Days per region | Leave days | Risks |

- Risks include:
  - Separate tickets, which do not protect the connection
  - Arrivals at night or very early in the morning
  - Fares that do not include bags
  - Airport changes in one city
  - Long layovers
  - Figures that are still estimates
- Apply the related `heuristics.md` tests to the candidates. For example, test if a stopover decreases the price in this direction. Also test if a round trip costs less than two one-way tickets.
- Remove each plan that exceeds a Phase 0 limit. Keep the best 3–4 plans. For each plan, give the total trip price per person and for the full party.

## Phase 4: Verify the finalists

- For each finalist segment that has only an estimated price, run a full search for the exact dates. Do not show an estimate as a price. If you cannot verify a price, label it as an estimate.
- Make sure that each connection between separate tickets is possible. Check the connection time and the airports.

## Phase 5: Deliverable

Give these items:

- A recommendation in one or two sentences. State the plan, the reason, and the main trade-off.
- A comparison of the finalists. Include cost, flights, dates and times, days in each place, and risks.
- A route map if you compare several plans. For a quick review, show the map inline. If the user will share it with other travelers, make an artifact page.
- Notes: fare types and bag rules, flagged estimates, and searches that gave no results or incomplete results.
- One proposed next step: verify more dates, watch a price, or book. Do not book an offer until the user explicitly approves that specific offer.

## Throughout

- If the user adds a constraint, airport, or city during the work, add it to the segment map. Search only the segments that it changes. Update the comparison table. Do not start again.
- When the user states durable trip facts, write them to memory. These facts include fixed dates, the party, priorities, and airport flexibility.
- After you complete the plan, propose additions to `heuristics.md` or `tool-notes.md` for each new pattern or tool behavior. Use the format of each file.
