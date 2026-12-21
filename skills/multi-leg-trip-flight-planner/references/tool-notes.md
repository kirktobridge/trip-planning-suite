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
- `find_deals`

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

### Searches

- If you give `date_from` and `date_to` to `search_flights`, the tool gets an airline calendar price for each day in the window. Then it does a full search for the cheapest day.
- The calendar prices are in EUR. They are estimates.
- To get a confirmed price for a day that is not the cheapest day, search that one date.
- Set `currency: "USD"` (or the currency of the travelers) on each call.
- Start searches that do not depend on each other in the same turn. They run at the same time.

### Gateway probes (rule D5)

- Use `find_deals` with `origin` = the destination airport, `month` = the travel month (`YYYY-MM`), and `currency`.
- It lists the best-value places from that airport, with the best day and an estimated total for the party. The prices are estimates.
- It does not give the return day. It does not give the airline.
- The cost of `find_deals` against the allowance is not known (2026-12). Count it as 1 search until you know the cost. Then update this note.
- `explore_destinations` is a different probe. It needs a `place` (a country, region, or continent). Use it only if `find_deals` gives too few places in the gateway area.

### Results

1. Call `get_flight_results` with `wait_for_all=true`.
2. A full search takes 1–3 minutes. If the result says "still running", call the tool again.
3. Set `_save_result_to_file=true` and a small `max_results`.
4. Use grep on the saved file. Copy only the lines that start with these items:
   - `Found`
   - `USUAL`
   - A rank number, for example `1. `
   - The date and time
   - `bags:`
   - `CHEAPEST NONSTOP`
   - `FASTEST`

This keeps the context small.

The results tell you to call `present_flight_options` and show cards. For a comparison of many searches, a summary table is acceptable. Use the cards when you show options that the user can book.

### Known problems

- **City codes:** Some city codes give no results, but the airport code works. Example (2026-12): BUH failed and OTP worked. Try the airport code.
- **Empty routes:** Some routes with many flights gave no results. Example (2026-12): BOS, ATL, DTW, FRA, ROM and WAW → AMM. These are gaps in search coverage (heuristic R3).
- **Refused one-way search:** LetsFG can refuse a one-way search that looks like the next segment of a multi-city trip. It then tells you to use `search_multi_city_flights`. If you want separate tickets, send the same call again. The search then runs.
- **Refused second date:** LetsFG can refuse a second single-date search on the same route. It then tells you to use a date window. Send the same call again to make the search run.

### Booking

Do not call `book_flight` until the user gives approval for one specific option.
