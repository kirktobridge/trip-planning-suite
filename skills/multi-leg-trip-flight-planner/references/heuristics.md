# Routing and pricing heuristics

This file is a list of patterns that can make a multi-segment trip cheaper or easier. Each entry is a hypothesis. Test it on the trip. Do not use it as a fact.

Rule D3 in `SKILL.md` gives the trigger for each entry. The numeric values are in `config.yaml`.

Prices and schedules change. The patterns stay true for longer than the examples.

The terms in this file have the meanings in the "Terms" table of `SKILL.md`.

## Entry format

Each entry has these fields:

| Field | Content |
|---|---|
| Pattern | The general idea. |
| Use when | The conditions that make the test worth doing. |
| Test | The searches or comparisons that show if the pattern is true for this trip. |
| Risks | The ways that the pattern can fail. |
| Examples | Dated examples. Add new examples. Remove examples that are older than approximately 3 years. |

Each entry has an ID. The letter shows the category:

| Letter | Category | Content |
|---|---|---|
| S | Shape | The structure of the trip. |
| P | Pricing | Where you can find lower prices. |
| C | Schedule | Problems with flight times and days. |
| R | Risk | What can go wrong. |

---

## Shape

### S1. Open jaw across a region

- **Pattern:** Enter a region at one airport. Leave from an airport at the other end of the region. Do not go back to the entry airport.
- **Use when:**
  - The items that the user must do are in a line across the region, for example north to south.
  - Both airports have flights to the next segment.
- **Test:**
  1. Get the price from the exit airport to the next destination.
  2. Get the price from the entry airport to the next destination.
  3. Compare the two prices. Add the ground time and ground cost that the open jaw saves.
- **Risks:** A small airport can have only one or two flights each day. Make sure that these flights arrive before the next fixed date.
- **Examples:** 2026-12, a segment from Jordan to Cairo. From Aqaba (south), the price was approximately $40 more than from Amman (north). But Aqaba saved a drive of approximately 4 hours back to the north after Petra and Wadi Rum.

### S2. Positioning through a gateway

- **Pattern:** Do not use one single ticket from home to the destination. Use one ticket from home to a gateway. Then use a separate cheap regional ticket from the gateway to the destination. The traveler can stay in the gateway for a short stopover.
- **Use when:**
  - Few flights go from home to the destination.
  - The single-ticket fares are high, or the routes are bad.
  - Cheap regional airlines fly from the gateway to the destination.
- **Test:**
  1. Select 5–10 candidate gateways.
  2. For each gateway, add the price of home → gateway and the price of gateway → destination.
  3. Add the hotel cost of the stopover nights.
  4. Compare each total with the best acceptable single-ticket fare.
- **Risks:**
  - S2 often works in only one direction (P1).
  - Separate tickets have connection risk (R1).
- **Examples:** 2026-12, Charlotte → Amman, end of July.
  - The best acceptable single ticket was approximately $1,063.
  - Charlotte → Athens (approximately $518) plus Athens → Amman (approximately $129) was approximately $647.
  - Charlotte → Bucharest (approximately $455) plus Bucharest → Amman (approximately $101) was approximately $557.

### S3. A carrier hub as a gateway

- **Pattern:** A cheap regional fare often connects at the carrier hub of the airline. That carrier hub can be a cheaper gateway than the first gateway.
- **Use when:** A cheap fare from a gateway to the destination connects in a different city.
- **Test:** Add the price of home → carrier hub and the price of carrier hub → destination (nonstop). Compare the total with the first gateway.
- **Examples:** 2026-12, the cheapest fare from Athens to Amman connected in Bucharest on Tarom. Bucharest as the gateway was approximately $90 cheaper for each traveler.

---

## Pricing

### P1. One-way long-haul prices change with direction

- **Pattern:** On the same route, a one-way long-haul fare can be much cheaper in one direction than in the other. In the high season, fares that leave from the destination side are often more expensive.
- **Use when:**
  - You plan the return of a gateway trip (S2).
  - You plan a one-way long-haul segment.
- **Test:**
  1. Get the price of gateway → home and home → gateway for the actual dates.
  2. Compare with a single ticket from the last destination to home.
- **Examples:** 2026-12, one-way fares from Europe to Charlotte in August were $530–860. One-way fares from Charlotte to Europe in July were approximately $410–520. A single Qatar ticket from Cairo to Charlotte (approximately $887) was cheaper than all the gateway returns.

### P2. Round trip against two one-way tickets

- **Pattern:** On some routes, a round trip is cheaper than two one-way tickets. On other routes, it is more expensive. Do not assume either result.
- **Use when:** The trip uses the same gateway outbound and on the return.
- **Test:** Do one round-trip search for the gateway dates. Compare the price with the total of the two one-way tickets.
- **Examples:** 2026-12, the round trip Charlotte ↔ Athens was $1,162. The two one-way tickets were approximately $518 outbound plus $702 or more for the return. The round trip saved little money and had worse routes.

### P3. Single ticket from a nearby hub

- **Pattern:** A nearby hub can have much cheaper long-haul fares than the home airport.
- **Use when:**
  - The home airport is in a small market.
  - One airline has most of the flights at the home airport.
- **Test:**
  1. Get the long-haul fare from 2–4 nearby hubs.
  2. Add the price of a positioning flight to each hub.
  3. Compare each total with the fare from home.
- **Examples:** 2026-12, Chicago → Amman on Turkish was $599 (14 hours, bag included). The best acceptable fare from Charlotte was $1,063.

### P4. Bag fees change the order of the plans

- **Pattern:** The cheapest fares often do not include bags (basic or light fares). If the travelers need checked bags, a full-service fare can be cheaper in total.
- **Use when:** The travelers need checked bags.
- **Test:** Add the bag fee of each airline before you compare the plans. If the fee is unknown, use rule D10 in `SKILL.md`.

### P5. Estimates are not confirmed prices

- **Pattern:** Calendar and date-grid prices are estimates. They can be 10–30% different from a full search. They can be in a different currency.
- **Test:** Do a full search for each finalist (Phase 4b of `SKILL.md`).

---

## Schedule

### C1. Routes that do not fly every day

- **Pattern:** Many regional routes do not fly every day. A day with no flight can change the length of the stopover.
- **Use when:** A plan needs one specific regional flight.
- **Test:** Search each candidate departure day separately. Do not search only the cheapest day in a date window.
- **Examples:** 2026-12, the Tarom nonstop from Bucharest to Amman flew on the nights of July 20 and July 22. It did not fly on July 21. Thus, the arrival moved from July 22 to July 23.

### C2. Departures just after midnight

- **Pattern:** A flight with the date of day N at 00:00–03:00 leaves on the night of day N−1. Travelers often read this incorrectly. They book the wrong date or lose a hotel night.
- **Test:** For each departure between 00:00 and 03:00, give the date on the ticket and the night that the flight leaves.

### C3. Buffer before a fixed date

- **Pattern:** For a fixed event, arrive one day or more before the event.
- **Test:** Search the arrival segment on 2 days. Then, if a flight is cancelled, the traveler has a different flight.

---

## Risk

### R1. Connections between separate tickets

- **Pattern:** If the first flight is late, no airline must help the traveler.
- **Prevention:** Keep a buffer longer than `config.connections.separate_safe_hours` between the flights. A night between the flights is better. A stopover gives this buffer. Rule D8 in `SKILL.md` gives the limits.

### R2. A change of airport in one city

- **Pattern:** A cheap plan can arrive at one airport and leave from a different airport in the same city. Examples: IST and SAW, JFK and LGA, LHR and STN.
- **Prevention:** Add the time and cost to go between the airports. Rule D9 in `SKILL.md` gives the default values.

### R3. Gaps in search coverage

- **Pattern:** If a search gives no results on a route that clearly has flights, the search failed. It does not show that there are no flights.
- **Prevention:** Try the search one more time with a different airport code or date (rule D13 in `SKILL.md`). If it fails again, report it to the user as a gap.
