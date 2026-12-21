# Search tool notes

This file gives work methods and known problems for each flight search tool. Add a section for each new tool.

The terms in this file have the meanings in the "Terms" table of `SKILL.md`.

## LetsFG (MCP)

The tools have names that start with `mcp__LetsFG_Book_the_best_flights_or_hotels__`.

### Setup

Load these schemas with ToolSearch, all in one call:

- `search_flights`
- `get_flight_results`
- `get_search_allowance`
- `search_multi_city_flights`
- `find_airports`
- `search_flights_flexible_dates`
- `explore_destinations`

### Allowance

Call `get_search_allowance` at the start (Phase 0a of `SKILL.md`).

LetsFG counts the allowance in credits. These were the values in 2026-12:

| Item | Value |
|---|---|
| Allowance | 60 credits. 60 new credits each day. |
| A new search | 1 credit |
| A different date on a route that you searched in the last 3 hours | 0.5 credit |
| The same search again | More credits each time |
| Maximum rate | 30 searches in 10 minutes |

Observed on 2026-12-21: 5 flight searches (one with a 4-day date window) and 2 probes (`find_deals`, `explore_destinations`) took the balance from 31.6 to 15.7 credits, approximately 16. This is more than the table gives. The cost of each call could not be found from this run. Until you know more, count each probe as 1 search (`config.search.cost_per_probe`), and check the allowance again after Wave 1.

### Searches

- If you give `date_from` and `date_to` to `search_flights`, the tool gets an airline calendar price for each day in the window. Then it does a full search for the cheapest day.
- The calendar prices are in EUR. They are estimates.
- To get a confirmed price for a day that is not the cheapest day, search that one date.
- Set `currency: "USD"` (or the currency of the travelers) on each call.
- Start searches that do not depend on each other in the same turn. They run at the same time.

### Gateway probes (rule D5)

- Use `explore_destinations` with `origin` = the destination airport, `place` = a continent or region from `trip.gateway_probe_places`, `date_from` = the date of the gateway segment, and `currency`. `planner.py plan` writes these calls.
- It lists places that you can fly to from that airport on that date, cheapest first, with `per_person` price, `distance_km` and `flight_hours`. The prices are estimates.
- Do not use `find_deals` for gateway probes. On 2026-12-21 it gave no places for a month 7 months away: its listings are for the next weekend only.
- Example (2026-12-21, AMM → Europe on 2027-07-22): IST $200, ATH $232, MAD $261, FCO $261 and 8 more. OTP (Bucharest) was not in the list, so a probe does not find every cheap regional gateway. The user's preferred gateways and rule D14 help with this.

### Saved files for the planner scripts

`get_flight_results` has no option to save its result to a file (2026-12). For each search:

1. Write the text of the `search_flights` answer to a file (`--start`). This keeps the calendar of a date window.
2. Write the text of the final `get_flight_results` answer to a file (`--results`). Copy at least the "Found N offers" line and every numbered offer block exactly. You can leave out the card, `say_now`, and the instructions.
3. For a probe, write the JSON answer to a file (`--probe`).
4. Run `planner.py ingest SEARCH_ID` with the files.

### Results

1. Call `get_flight_results` with `wait_for_all=true`.
2. A full search takes 1–3 minutes. If the result says "still running", call the tool again.
3. Set `response_mode: "full"` and `max_results` to `config.search.max_results`. The `full` mode gives the `leg:` lines, which the scripts need.
4. Save the result to a file and ingest it (refer to "Saved files for the planner scripts"). Do not copy offers into your reply.

The results tell you to call `present_flight_options` and show cards. For a comparison of many searches, a summary table is acceptable. Use the cards when you show options that the user can book.

### Known problems

- **Stops in the header:** For a self-transfer offer, the header can list wrong stops. Example (2026-12-21): OTP → AMM "2 stops in Istanbul (IST), Bucharest (OTP)", but the legs are OTP → IST and IST → AMM. The `leg:` lines are correct. The scripts use the legs for self-transfers and count connections as the larger of the two values.
- **Calendar currency:** The calendar in a date-window answer is in EUR, also when `currency` is USD.

- **City codes:** Some city codes give no results, but the airport code works. Example (2026-12): BUH failed and OTP worked. Try the airport code.
- **Empty routes:** Some routes with many flights gave no results. Example (2026-12): BOS, ATL, DTW, FRA, ROM and WAW → AMM. These are gaps in search coverage (heuristic R3).
- **Refused one-way search:** LetsFG can refuse a one-way search that looks like the next segment of a multi-city trip. It then tells you to use `search_multi_city_flights`. If you want separate tickets, send the same call again. The search then runs.
- **Refused second date:** LetsFG can refuse a second single-date search on the same route. It then tells you to use a date window. Send the same call again to make the search run.

### Booking

Do not call `book_flight` until the user gives approval for one specific option.
