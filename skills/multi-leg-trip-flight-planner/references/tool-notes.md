# Search tool notes

This file gives the behavior and known problems of each flight search tool. Add a section for each new tool. The procedure that uses the tool is in `SKILL.md` and `references/wave-runner.md`.

The terms in this file have the meanings in the "Terms" table of `SKILL.md`.

## LetsFG (MCP)

The tools have names that start with `mcp__LetsFG_Book_the_best_flights_or_hotels__`.

### Tools

The planner uses these tools:

- `search_flights`
- `get_flight_results`
- `get_search_allowance`
- `search_multi_city_flights`
- `find_airports`
- `search_flights_flexible_dates`
- `explore_destinations`

### Allowance

`get_search_allowance` gives the balance. LetsFG counts the allowance in credits. These were the values in 2026-12:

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
- Searches that start in the same turn run at the same time.

### Gateway probes (rule D5)

- `explore_destinations` needs an `origin`, a `place` (a country, region or continent) and a `date_from`. It lists places that you can fly to from that airport on that date, cheapest first, with `per_person` price, `distance_km` and `flight_hours`. The prices are estimates.
- Do not use `find_deals` for gateway probes. On 2026-12-21 it gave no places for a month 7 months away: its listings are for the next weekend only.
- Example (2026-12-21, AMM → Europe on 2027-07-22): IST $200, ATH $232, MAD $261, FCO $261 and 8 more. OTP (Bucharest) was not in the list, so a probe does not find every cheap regional gateway. The user's preferred gateways and rule D14 help with this.

### Results

- `search_flights` gives only a `search_id`. `get_flight_results` gives the offers. A full search takes 1–3 minutes; with `wait_for_all=true`, one call waits up to approximately 40 seconds and can answer "still running".
- `get_flight_results` costs no credits and has no option to save its answer to a file (2026-12).
- The planner reads the lines from "Found N offers" (or "No flights found") to the last numbered offer. It does not read the card, `say_now`, or the instructions.

**Size of a result (2026-12-21):** A result has approximately 2,500 tokens of instructions and display text, whatever the settings. In `full` mode, the first read also has a card of approximately 1,500 tokens, and each offer has `leg:` lines. `summary` mode leaves out the card and the `leg:` lines. The `leg:` lines are the only source of the times of each ticket in a self-transfer.

Each result tells the reader to print a card and call `present_flight_options`. These instructions are for a traveler-facing chat. The planner does not follow them.

### Known problems

- **Stops in the header:** For a self-transfer offer, the header can list wrong stops. Example (2026-12-21): OTP → AMM "2 stops in Istanbul (IST), Bucharest (OTP)", but the legs are OTP → IST and IST → AMM. The `leg:` lines are correct.
- **Party of two or more:** The offer header changes to "1. 384 USD total for 2 (192 USD per person) — ...". Found by the wave subagent on 2026-12-21.
- **Calendar currency:** The calendar in a date-window answer is in EUR, also when `currency` is USD.
- **City codes:** Some city codes give no results, but the airport code works. Example (2026-12): BUH failed and OTP worked. Try the airport code.
- **Empty routes:** Some routes with many flights gave no results. Example (2026-12): BOS, ATL, DTW, FRA, ROM and WAW → AMM. These are gaps in search coverage (heuristic R3).
- **Refused one-way search:** LetsFG can refuse a one-way search that looks like the next segment of a multi-city trip. It then tells you to use `search_multi_city_flights`. If you want separate tickets, send the same call again. The search then runs.
- **Refused second date:** LetsFG can refuse a second single-date search on the same route. It then tells you to use a date window. Send the same call again to make the search run.

### Other ways to call LetsFG (checked 2026-12-21, not used)

The source is the public repository `letsfg/letsfg`, commit `2dcc61e`.

- **Website routes (`/api/search`, `/api/results/{id}`):** Do not call them directly. `docs/mcp.md` says that they are for the website and can change without notice.
- **`letsfg` CLI and Python SDK (`letsfg search … --json`):** These are allowed. They need a one-time approval (`letsfg auth`), and no card or developer key. But two files in the repository say that this route allows only 3 searches in 10 minutes (for the MCP limit, refer to "Allowance"). A trip of 25 searches would take approximately 80 minutes. The JSON gives the full journey times, `is_combo` for a self-transfer, and `ancillaries.checked_bag`, but no times for each flight. Use the CLI only for a small number of searches, for example to check one finalist again.
- **Developer API (`X-API-Key`):** This is a separate paid product. Search needs a connected card. 200 searches are free after each booking, then 500 searches cost $5.

The planner uses the MCP, with a subagent for each wave.
