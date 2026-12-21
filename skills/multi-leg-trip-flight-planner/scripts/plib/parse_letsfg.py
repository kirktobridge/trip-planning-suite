"""Parse LetsFG MCP output into plain data.

LetsFG returns text meant for people. Only the parts below are read:
- The "Found N offers" header and the numbered offer blocks of get_flight_results.
- The "No flights found" message.
- The "CALENDAR (...)" line in the search_flights start message (date windows).
- The JSON of explore_destinations and find_deals.

If LetsFG changes its format, the tests in tests/test_parse_letsfg.py fail first.
"""

from __future__ import annotations

import ast
import json
import re
from datetime import date, datetime

# A party of 2 or more gets "384 USD total for 2 (192 USD per person)". Keep the per-person price.
OFFER_HEAD = re.compile(
    r"^(?P<rank>\d+)\. (?:(?P<total>[\d.,]+) (?P<tcur>[A-Z]{3}) total for (?P<seats>\d+) \()?"
    r"(?P<price>[\d.,]+) (?P<cur>[A-Z]{3})(?: per person\))? — (?P<airline>.+?) — "
    r".*?\((?P<orig>[A-Z]{3})\) -> .*?\((?P<dest>[A-Z]{3})\) — (?P<stops>.+?), "
    r"(?P<h>\d+)h(?P<m>\d+)m\s*$"
)
DEPARTS = re.compile(
    r"departs (?P<d1>\d{4}-\d{2}-\d{2}) (?P<t1>\d{1,2}:\d{2} [AP]M) arrives "
    r"(?P<d2>\d{4}-\d{2}-\d{2}) (?P<t2>\d{1,2}:\d{2} [AP]M)"
)
LAYOVER = re.compile(r"(?P<code>[A-Z]{3}) \((?P<h>\d+)h(?P<m>\d+)m\)")
FOUND = re.compile(r"Found (?P<n>\d+) offers, cheapest (?P<cheapest>[\d.,]+) \(search_id: (?P<sid>[\w-]+)\)")
USUAL = re.compile(r"USUAL PRICE FOR THIS TRIP: about (?P<usual>[\d.,]+) (?P<cur>[A-Z]{3})")
NO_FLIGHTS = re.compile(r"No flights found for this route and date \(search (?P<sid>[\w-]+)")
CAL_ENTRY = re.compile(r"(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) (?P<day>\d{1,2}) (?P<mon>[A-Z][a-z]{2}) ~(?P<price>[\d.,]+)")
DAY_CHOSEN = re.compile(r"DAY CHOSEN: (?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) (?P<day>\d{1,2}) (?P<mon>[A-Z][a-z]{2})")
SEARCH_ID = re.compile(r'"search_id": "(?P<sid>[\w-]+)"')
MONTHS = {m: i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], start=1)}


def _num(text: str) -> float:
    return float(text.replace(",", ""))


def _local(d: str, t: str) -> str:
    return datetime.strptime(f"{d} {t}", "%Y-%m-%d %I:%M %p").isoformat(timespec="minutes")


def parse_results(text: str) -> dict:
    """Parse the text of get_flight_results.

    Returns {"status": "ok"|"empty"|"unknown", "search_id", "found", "usual_price", "offers": [...]}.
    """
    empty = NO_FLIGHTS.search(text)
    if empty:
        return {"status": "empty", "search_id": empty.group("sid"), "found": 0, "usual_price": None, "offers": []}

    found = FOUND.search(text)
    usual = USUAL.search(text)
    offers = [_parse_block(block) for block in _offer_blocks(text)]
    offers = [o for o in offers if o is not None]
    status = "ok" if offers else ("empty" if found and int(found.group("n")) == 0 else "unknown")
    return {
        "status": status,
        "search_id": found.group("sid") if found else None,
        "found": int(found.group("n")) if found else len(offers),
        "usual_price": _num(usual.group("usual")) if usual else None,
        "offers": offers,
    }


def _offer_blocks(text: str):
    block: list[str] = []
    for line in text.splitlines():
        if OFFER_HEAD.match(line):
            if block:
                yield block
            block = [line]
        elif block:
            if line.strip() == "" and block[-1].strip() == "":
                continue
            if not line.startswith("   ") and line.strip():
                yield block
                block = []
            else:
                block.append(line)
    if block:
        yield block


def _parse_block(lines: list[str]) -> dict | None:
    head = OFFER_HEAD.match(lines[0])
    if not head:
        return None
    offer = {
        "rank": int(head.group("rank")),
        "price": _num(head.group("price")),  # Per person.
        "party_total": _num(head.group("total")) if head.group("total") else None,
        "currency": head.group("cur"),
        "airline": head.group("airline"),
        "origin": head.group("orig"),
        "destination": head.group("dest"),
        "duration_min": int(head.group("h")) * 60 + int(head.group("m")),
        "depart": None,
        "arrive": None,
        "stops": [],
        "layovers_min": [],
        "flights": [],
        "bags_checked_included": None,
        "fare": None,
        "refundable": None,
        "separate_tickets": False,
        "legs": [],
        "offer_id": None,
        "link": None,
    }
    for raw in lines[1:]:
        line = raw.strip()
        if m := DEPARTS.match(line):
            offer["depart"] = _local(m.group("d1"), m.group("t1"))
            offer["arrive"] = _local(m.group("d2"), m.group("t2"))
        elif line.startswith("flights:"):
            flights, _, stops = line[len("flights:"):].partition("|")
            offer["flights"] = [f.strip() for f in flights.split(",") if f.strip()]
            for lm in LAYOVER.finditer(stops):
                offer["stops"].append(lm.group("code"))
                offer["layovers_min"].append(int(lm.group("h")) * 60 + int(lm.group("m")))
        elif line.startswith("bags:"):
            bags, _, fare = line[len("bags:"):].partition("| fare:")
            offer["bags_checked_included"] = "Checked bag included" in bags
            if fare.strip():
                offer["fare"] = fare.strip()
        elif line.startswith("fare:"):
            offer["fare"] = line[len("fare:"):].strip()
        elif line.startswith("NON-REFUNDABLE"):
            offer["refundable"] = False
        elif line.startswith("REFUNDABLE") or "REFUNDABLE FARE" in line:
            offer["refundable"] = True
        elif line.startswith("SEPARATE TICKETS"):
            offer["separate_tickets"] = True
        elif line.startswith("leg:"):
            try:
                offer["legs"].append(ast.literal_eval(line[len("leg:"):].strip()))
            except (ValueError, SyntaxError):
                pass
        elif line.startswith("offer_id:"):
            offer["offer_id"] = line.split(":", 1)[1].strip()
        elif line.startswith("link:"):
            offer["link"] = line.split(":", 1)[1].strip()
    if offer["legs"]:
        first, last = offer["legs"][0], offer["legs"][-1]
        offer["depart"] = first.get("departure_time", offer["depart"])[:16]
        offer["arrive"] = last.get("arrival_time", offer["arrive"])[:16]
    offer["self_transfers"] = _self_transfers(offer["legs"])
    if offer["self_transfers"]:
        offer["separate_tickets"] = True
    elif offer["separate_tickets"] and offer["stops"]:
        offer["self_transfers"] = _inferred_self_transfer(offer)
    return offer


def _inferred_self_transfer(offer: dict) -> list[dict]:
    """Summary mode has no `leg:` lines. Take the longest layover as the change of ticket.

    LetsFG builds a self-transfer with a buffer, so the change of ticket is usually the
    longest layover. The record is marked "inferred"; its times are not known.
    """
    i = max(range(len(offer["layovers_min"])), key=lambda k: offer["layovers_min"][k])
    code = offer["stops"][i]
    return [{"arrive_airport": code, "depart_airport": code, "arrive": None, "depart": None,
             "gap_min": offer["layovers_min"][i], "inferred": True}]


def _self_transfers(legs: list[dict]) -> list[dict]:
    out = []
    for prev, nxt in zip(legs, legs[1:]):
        if prev.get("ticket") is None or prev.get("ticket") == nxt.get("ticket"):
            continue
        arr = datetime.fromisoformat(prev["arrival_time"])
        dep = datetime.fromisoformat(nxt["departure_time"])
        out.append({
            "arrive_airport": prev["destination"],
            "depart_airport": nxt["origin"],
            "arrive": prev["arrival_time"][:16],
            "depart": nxt["departure_time"][:16],
            "gap_min": int((dep - arr).total_seconds() // 60),
        })
    return out


def parse_search_start(text: str, date_from: str) -> dict:
    """Parse the search_flights start message: search_id and calendar estimates."""
    year = int(date_from[:4])
    start_month = int(date_from[5:7])
    sid = SEARCH_ID.search(text)
    calendar = {}
    cal_part = text.split("CALENDAR", 1)[1] if "CALENDAR" in text else ""
    for m in CAL_ENTRY.finditer(cal_part):
        month = MONTHS[m.group("mon")]
        y = year + 1 if month < start_month else year  # Window that crosses a year end.
        calendar[date(y, month, int(m.group("day"))).isoformat()] = _num(m.group("price"))
    chosen = DAY_CHOSEN.search(text)
    chosen_day = None
    if chosen:
        month = MONTHS[chosen.group("mon")]
        y = year + 1 if month < start_month else year
        chosen_day = date(y, month, int(chosen.group("day"))).isoformat()
    return {
        "search_id": sid.group("sid") if sid else None,
        "calendar": calendar,
        "calendar_currency": "EUR" if calendar else None,
        "day_chosen": chosen_day,
    }


def parse_probe(text: str) -> dict:
    """Parse explore_destinations or find_deals JSON into a list of places."""
    data = json.loads(text)
    places = []
    if "destinations" in data:  # explore_destinations
        for d in data["destinations"]:
            places.append({
                "iata": d["iata"],
                "city": d.get("city"),
                "price": d.get("per_person", d.get("total")),
                "currency": d.get("currency"),
                "distance_km": d.get("distance_km"),
            })
        source = "explore_destinations"
    else:  # find_deals
        for d in data.get("deals", []):
            places.append({
                "iata": d.get("iata") or d.get("destination"),
                "city": d.get("city"),
                "price": d.get("per_person", d.get("total") or d.get("price")),
                "currency": d.get("currency"),
                "distance_km": d.get("distance_km"),
            })
        source = "find_deals"
    places = [p for p in places if p["iata"]]
    places.sort(key=lambda p: (p["price"] is None, p["price"] or 0))
    return {"origin": data.get("origin"), "source": source, "places": places}
