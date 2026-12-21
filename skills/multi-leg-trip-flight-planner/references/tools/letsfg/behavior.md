# LetsFG behavior

This file gives facts about the LetsFG MCP: what it does and its known problems. How the planner uses LetsFG is in `usage.md`. Each fact has the date when it was seen.

The terms in this file have the meanings in the "Terms" table of `SKILL.md`.

## Tools

The tool names start with `mcp__LetsFG_Book_the_best_flights_or_hotels__`. These tools are related to flight search:

| Tool | What it does |
|---|---|
| `search_flights` | Starts a one-way or round-trip search. Gives a `search_id`, not offers. |
| `get_flight_results` | Gives the offers of a search. |
| `get_search_allowance` | Gives the credit balance and the limits. |
| `explore_destinations` | Lists places that you can fly to from one airport on one date. |
| `find_deals` | Lists best-value places from one airport. |
| `find_airports` | Gives the airport and city codes for a name. |
| `search_multi_city_flights` | Searches a multi-city trip. |
| `search_flights_flexible_dates` | Searches a round trip with open dates. |
| `present_flight_options`, `book_flight`, `watch_price` | Show offers to a traveler, book an offer, and watch a price. |

## Allowance

LetsFG counts the allowance in credits. `get_search_allowance` gave these values on 2026-12-21:

| Item | Value |
|---|---|
| Allowance | 60 credits. 60 new credits each day. |
| A new search | 1 credit |
| A different date on a route that was searched in the last 3 hours | 0.5 credit |
| The same search again | More credits each time |
| Maximum rate | 30 searches in 10 minutes |
| `get_flight_results` | No credits |

On 2026-12-21, 5 flight searches (one with a 4-day date window) and 2 probes (`find_deals`, `explore_destinations`) took the balance from 31.6 to 15.7 credits, approximately 16. This is more than the table gives.

On 2026-12-21 (later), 1 flight search (2 adults, one date) and 1 `explore_destinations` probe took the balance from 55.9 to 54.9 credits. The search count went up by 1 only. So the probe used approximately no credits. This is one observation.

## Searches

- With `date_from` and `date_to`, `search_flights` gets an airline calendar price for each day in the window. Then it does a full search for the cheapest day only.
- The calendar prices are estimates. They are in EUR, also when `currency` is USD.
- Searches that start in the same turn run at the same time.

## Results

- A full search takes 1–3 minutes. With `wait_for_all=true`, one `get_flight_results` call waits up to approximately 40 seconds. It can answer "still running".
- `get_flight_results` has no option to save its answer to a file (2026-12).
- The offer list starts at the line "Found N offers" (or "No flights found") and ends at the last numbered offer block. The rest of the answer is a card, `say_now` lines, and instructions.
- The instructions tell the reader to print a card and to call `present_flight_options`. They are written for a chat with a traveler.
- **Size (2026-12-21):** An answer has approximately 2,500 tokens of instructions and display text, whatever the settings. In `full` mode, the first read also has a card of approximately 1,500 tokens, and each offer has `leg:` lines. `summary` mode has no card and no `leg:` lines.
- The `leg:` lines are the only source of the times of each ticket in a self-transfer.

## Probes

- `explore_destinations` needs an `origin`, a `place` (a country, region or continent) and a `date_from`. It lists places, cheapest first, with `per_person` price, `distance_km` and `flight_hours`. The prices are estimates.
- `find_deals` lists deals for the next weekend only. On 2026-12-21 it gave no places for a month 7 months away.
- Example (2026-12-21, AMM → Europe on 2027-07-22): IST $200, ATH $232, MAD $261, FCO $261 and 8 more. OTP (Bucharest) was not in the list, but OTP → AMM had cheap fares.

## Known problems

- **Stops in the header:** For a self-transfer offer, the header can list wrong stops. Example (2026-12-21): OTP → AMM "2 stops in Istanbul (IST), Bucharest (OTP)", but the legs are OTP → IST and IST → AMM. The `leg:` lines are correct.
- **Party of two or more:** The offer header changes to "1. 384 USD total for 2 (192 USD per person) — ..." (2026-12-21).
- **City codes:** Some city codes give no results, but the airport code works. Example (2026-12): BUH failed and OTP worked.
- **Empty routes:** Some routes with many flights gave no results. Example (2026-12): BOS, ATL, DTW, FRA, ROM and WAW → AMM.
- **Refused one-way search:** LetsFG can refuse a one-way search that looks like the next segment of a multi-city trip, and suggest `search_multi_city_flights`. The same call, sent again, runs.
- **Refused second date:** LetsFG can refuse a second single-date search on the same route, and suggest a date window. The same call, sent again, runs.

## Other ways to reach LetsFG

Source: the public repository `letsfg/letsfg`, commit `2dcc61e` (checked 2026-12-21).

- **Website routes (`/api/search`, `/api/results/{id}`):** `docs/mcp.md` says that they are for the website and can change without notice.
- **`letsfg` CLI and Python SDK (`letsfg search … --json`):** `docs/mcp.md` allows them. They need a one-time approval (`letsfg auth`), and no card or developer key. Two files in the repository say that this route allows only 3 searches in 10 minutes. The JSON gives the full journey times, `is_combo` for a self-transfer, and `ancillaries.checked_bag`, but no times for each flight.
- **Developer API (`X-API-Key`):** A separate paid product. Search needs a connected card. 200 searches are free after each booking. After that, 500 searches cost $5.
