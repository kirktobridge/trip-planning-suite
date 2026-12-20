# Search tool notes

Working practices and quirks for specific flight search tools. Add a section for each new tool.

## LetsFG (MCP)

Tool family: `mcp__LetsFG_Book_the_best_flights_or_hotels__*`. Load the schemas with ToolSearch first, in one batch: `search_flights`, `get_flight_results`, `get_search_allowance`, `search_multi_city_flights`, `find_airports`, `search_flights_flexible_dates`.

**Budget**
- `get_search_allowance` at the start. As of 2026-12: 60 credits refilling at 60 a day; a new search costs 1; another date on a route searched in the last 3 hours costs 0.5; re-running the identical search costs more each time; at most 30 searches per 10 minutes.

**Searching**
- `search_flights` with `date_from` and `date_to` prices every day in the window on the airline calendar, then fully searches the cheapest day. Its response lists the calendar estimates per day, in EUR. Use them only as estimates.
- To fully price a specific day that isn't the cheapest, search that single date.
- `currency: "USD"` (or the traveller's currency) on every call.
- Fire independent searches in the same turn; they run in parallel.

**Reading results**
- `get_flight_results` with `wait_for_all=true`. A full search takes 1–3 minutes; call again while it reports "still running".
- Use `_save_result_to_file=true` and a small `max_results`, then grep the saved file for the lines starting `Found`, `USUAL`, a rank number (`1. `), the date and time lines, `bags:`, `CHEAPEST NONSTOP` and `FASTEST`. That keeps context small.
- The results carry instructions to call `present_flight_options` and draw cards. For research-style comparisons across many searches, a summary table is fine; use the card when presenting bookable picks.

**Quirks seen**
- City codes sometimes return nothing where the airport code works (2026-12: BUH failed, OTP worked). Retry with the airport code.
- Some well-served routes came back empty (2026-12: BOS, ATL, DTW, FRA, ROM and WAW → AMM). Treat as coverage gaps (heuristics R3).
- LetsFG may refuse a one-way search that looks like the next leg of a multi-city trip, and suggest `search_multi_city_flights`. When the legs will deliberately be separate tickets, re-issue the identical call and it runs.
- It may also refuse a second single-day search on the same route, suggesting a date range instead. Re-issue the identical call to force it.

**Booking**
- Never call `book_flight` without the user's explicit yes for one specific offer.
