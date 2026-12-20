---
name: multi-leg-trip-flight-planner
description: Plan and price multi-leg or open-jaw trips (stopovers, gateway cities, fixed-date events) with a flight search tool; use when finding the cheapest sensible routing across several segments.
---

# Multi-leg trip flight planner

A repeatable process for pricing trips with several segments, such as home → stopover city → region A → region B → home. The goal is the cheapest routing that respects hard dates and comfort limits. It works phase by phase so constraints don't surface halfway through and force searches to be redone.

These instructions are deliberately region-neutral. Two reference files hold everything else:

- `references/heuristics.md`: an ontology of routing and pricing patterns. Each entry says when the pattern applies, how to test it, and dated real-world examples. Read it during Phases 1 and 3. Treat entries as hypotheses to check, never as facts about a route.
- `references/tool-notes.md`: quirks and working practices for specific search tools (currently LetsFG). Read the section for the tool in use before Phase 2.

## Phase 0: Constraint intake (one round of questions, before any search)

Ask only what isn't already known from memory or the conversation. Use a structured question tool where available.

- **Hard dates:** fixed events (a tour, a wedding, a conference) and any buffer around them.
- **Ground segments:** days wanted in each region and the must-do items there. Must-do items decide which airports are acceptable, so ask what the person wants to see before assuming the main airport.
- **Allowed airports:** every acceptable entry and exit airport per region, plus nearby home airports the traveller would use.
- **Stopovers:** acceptable length, any wish-list cities, and whether the stopover is wanted for itself or only worth it if it saves money.
- **Comfort limits:** maximum total travel hours, maximum connections, whether separate tickets are OK, whether overnight or very early arrivals are OK.
- **Party and bags:** headcount, and whether checked bags are needed.
- **Work or calendar constraints:** which days cost leave. Apply any leave-minimizing method stored in memory.

If no one is available to answer, state the assumptions taken and proceed.

## Phase 1: Segment map

Write the trip as a chain of segments, each with a date window:
`Home → [Gateway out] → Region A (entry / exit airport) → Region B → [Gateway back] → Home`

- Each arrow is a segment that can be priced as its own one-way.
- Bracketed gateways are optional. Each one is a variable: none, or one of N candidate cities.
- Check `heuristics.md` for patterns that change the map's shape, such as open-jaw entry and exit, or positioning flights.

## Phase 2: Broad scan

- Check the tool's search budget first, then plan the scan to fit it. Roughly: broad scan 60%, verification 25%, slack 15%.
- For each long segment, scan a wide set of candidate origins or destinations: major hubs in the home country, plus hubs in other regions served by cheap regional carriers. Pick the candidates from the geography of this trip, not from a fixed list.
- Price the single-ticket baseline for the whole outbound and return journeys, to compare against.
- Use date-window or calendar pricing where the tool offers it. Treat calendar figures as estimates and label them that way.
- Run independent searches in parallel. Save large results to files and extract the key fields, rather than loading full result sets into context.
- Record service-pattern facts as they appear: days of the week a route operates, departure times just after midnight, airports in the same city that need a transfer between them.

## Phase 3: Build and rank combinations

Build each candidate plan from its segments and compare them in one table:

| Plan | Total per person | Flights | Travel hours | Stopover hours | Days per region | Leave days | Risks |

- Risks: separate tickets (no protected connection), arrivals at unsociable hours, bag-less fares, airport changes in the same city, long layovers, any figures that are still estimates.
- Run the relevant `heuristics.md` checks against the candidates (for example, whether a stopover saves money in this direction, or whether a round trip beats two one-ways).
- Drop any plan that breaks a Phase 0 limit. Keep the top 3–4, and give each a whole-trip total per person and for the whole party.

## Phase 4: Verify the finalists

- Run full searches for the exact dates of every finalist segment that is still an estimate. Don't present an estimate as a price. If verification isn't possible, label it as an estimate.
- Check that connections between separate tickets are workable.

## Phase 5: Deliverable

- A recommendation in one or two sentences: which plan, why, and the main trade-off.
- A comparison of the finalists (cost, flights, dates and times, days in each place, risks).
- A route map when several plans are being compared: inline for a quick look, or an artifact page if it will be shared with travel companions.
- Notes: fare types and bag rules, flagged estimates, and searches that came back empty or with gaps.
- Offer one next step: verify more dates, watch a price, or book. Never book without the user's explicit yes for one specific offer.

## Throughout

- When the user adds a constraint, airport or city mid-stream, slot it into the segment map, search only the affected segments, and update the comparison table instead of starting over.
- Write durable trip facts (fixed dates, party, priorities, airport flexibility) to memory as they're stated.
- After the trip is planned, propose additions to `heuristics.md` or `tool-notes.md` for any pattern or quirk that was new. Add them in the files' own formats.
