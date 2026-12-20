# Routing and pricing heuristics

An ontology of patterns that can make multi-leg trips cheaper or easier. Each entry is a **hypothesis to test** on the trip at hand, not a rule. Prices and schedules change; the patterns last longer than any example.

Entry format:
- **Pattern:** the general idea.
- **Applies when:** the conditions that make it worth checking.
- **Test:** the searches or comparisons that confirm or reject it.
- **Watch for:** failure modes.
- **Observed:** dated examples. Add new ones; drop examples older than about 3 years.

Categories: Shape (how the trip is laid out), Pricing (where money hides), Schedule (timing quirks), Risk (what can go wrong).

---

## Shape

### S1. Open-jaw across a region
- **Pattern:** Enter a region at one end and leave from the other, rather than returning to the entry airport.
- **Applies when:** the must-do items run along a line (north to south, coast to interior), and both ends have an airport with service to the next segment.
- **Test:** price exit-airport → next destination against entry-airport → next destination. Add the ground time or cost the open-jaw saves.
- **Watch for:** secondary airports with only one or two daily flights; check those flights land in time for the next hard date.
- **Observed:** 2026-12, a Jordan → Cairo leg. Out of Aqaba (south) was about $40 more than out of Amman (north), but saved roughly a 4-hour drive back north after Petra and Wadi Rum.

### S2. Positioning through a gateway city (stopover)
- **Pattern:** Instead of one ticket home → destination, take one ticket home → a well-connected gateway, then a separate cheap regional ticket gateway → destination. The stopover can double as a short city visit.
- **Applies when:** the destination is poorly served from home, the single-ticket fares are high or the routings are poor, and the gateway has cheap regional carriers to the destination.
- **Test:** for 5–10 candidate gateways, (home → gateway) + (gateway → destination) against the best reasonable single-ticket fare. Count the stopover nights' hotel cost.
- **Watch for:** S2 often works in one direction only (see P1). Separate tickets carry connection risk (R1).
- **Observed:** 2026-12, Charlotte → Amman, late July. The best reasonable single ticket was about $1,063. Charlotte → Athens about $518 plus Athens → Amman about $129 came to about $647; Charlotte → Bucharest about $455 plus Bucharest → Amman about $101 came to about $557.

### S3. The connection city is a candidate stopover
- **Pattern:** Cheap regional fares often connect through a carrier's home hub. That hub can itself be a cheaper stopover city than the one you started from.
- **Applies when:** a cheap gateway → destination fare routes through another city.
- **Test:** price home → that hub, plus hub → destination nonstop.
- **Observed:** 2026-12, Athens → Amman's cheapest fare connected through Bucharest on Tarom. Using Bucharest as the stopover instead was about $90 per person cheaper overall.

---

## Pricing

### P1. Direction asymmetry on one-way long-haul fares
- **Pattern:** One-way long-haul fares can be much cheaper in one direction than the other on the same route. Peak-season fares out of the destination's side are often the expensive ones.
- **Applies when:** building a positioning (S2) return, or any one-way long-haul leg.
- **Test:** price both directions of the gateway ↔ home leg for the actual dates. Compare against a single ticket home from the final destination.
- **Observed:** 2026-12, August Europe → Charlotte one-ways cost $530–860, against about $410–520 Charlotte → Europe in July. A single Qatar ticket Cairo → Charlotte (about $887) beat every stopover return.

### P2. Round trip vs two one-ways
- **Pattern:** On some routes a round trip costs less than two one-ways; on others it costs more. Don't assume either.
- **Applies when:** the gateway is used in both directions.
- **Test:** one round-trip search for gateway dates, against the sum of the two one-ways.
- **Observed:** 2026-12, Charlotte ↔ Athens round trip $1,162, against about $518 out plus $702+ back, so the round trip saved little, with worse routings.

### P3. Single-ticket baseline from a nearby hub
- **Pattern:** A hub a short positioning flight from home may have much cheaper long-haul fares than home itself.
- **Applies when:** home is a secondary market, or dominated by one airline.
- **Test:** long-haul fare from 2–4 nearby hubs, plus a separate positioning ticket. Compare against home.
- **Observed:** 2026-12, Chicago → Amman on Turkish was $599 (14h, bag included), against $1,063 for the best reasonable fare from Charlotte.

### P4. Bags change the ranking
- **Pattern:** The cheapest fares are often bag-less (basic or light). Once checked bags are added, a pricier full-service fare can win.
- **Applies when:** the traveller needs checked bags.
- **Test:** add each airline's bag fee before ranking.

### P5. Calendar estimates vs real fares
- **Pattern:** Calendar or date-grid prices are approximate. They can differ by 10–30% from a full search, and may be in another currency.
- **Test:** always verify finalists with full searches (Phase 4).

---

## Schedule

### C1. Routes that skip days
- **Pattern:** Many regional routes don't fly daily. A missing weekday can force the stopover length.
- **Applies when:** a plan depends on one specific regional flight.
- **Test:** search each candidate departure day separately, not just the cheapest day in a window.
- **Observed:** 2026-12, Tarom's Bucharest → Amman nonstop ran on the nights of July 20 and 22 but not July 21, which moved the arrival from the 22nd to the 23rd.

### C2. Departures just after midnight
- **Pattern:** A flight dated day N at 00:00–03:00 leaves on the night of day N−1. People misread it and book the wrong date, or lose a hotel night.
- **Test:** whenever a departure is between midnight and 3am, state both the ticket date and the night it actually leaves.

### C3. Fixed-date buffer
- **Pattern:** For a fixed event, arrive at least the day before. Search the arrival leg over 2 days so a cancellation still leaves a fallback.

---

## Risk

### R1. Separate-ticket connections
- **Pattern:** No protection if the first ticket is late. Mitigate with a buffer of at least half a day, ideally an overnight; a stopover city is a natural buffer.

### R2. Same-city airport changes
- **Pattern:** Cheap combinations can land at one airport and leave from another in the same city (for example IST and SAW, JFK and LGA, LHR and STN). Count the transfer time and cost.

### R3. Search coverage gaps
- **Pattern:** "No flights found" on a route with obvious service usually means the search failed, not that there are no flights. Retry once with a different code or date; otherwise report it as a gap.
