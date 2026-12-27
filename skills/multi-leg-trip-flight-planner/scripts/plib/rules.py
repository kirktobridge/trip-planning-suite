"""Decision rules D1-D15 of SKILL.md, as pure functions on the state dict.

Each function reads the state and the config and returns new data. The CLI in
planner.py writes the results back to the state file.
"""

from __future__ import annotations

import math
from collections import Counter
from datetime import date, datetime, timedelta
from typing import Any

from .config import Config
from .registry import rule
from .geo import Airports, UnknownAirport

# ---------------------------------------------------------------- helpers


def d(s: str) -> date:
    return date.fromisoformat(s[:10])


def iso(x: date) -> str:
    return x.isoformat()


def hhmm(s: str) -> str:
    return s[11:16]


def travelers(trip: dict) -> int:
    party = trip.get("party", {})
    return int(party.get("adults", 1)) + int(party.get("children", 0))


def airports_for(state: dict) -> Airports:
    return Airports(state.get("trip", {}).get("extra_airports"))


def config_for(state: dict) -> Config:
    return Config.load(state.get("trip", {}).get("user_values"))


def in_time_range(t: str, start: str, end: str) -> bool:
    """True if HH:MM t is in [start, end]; the range can cross midnight."""
    if start <= end:
        return start <= t <= end
    return t >= start or t <= end


# ---------------------------------------------------------------- D1, budget


@rule("D1")
def d1_limits(cfg: Config, trip: dict) -> dict:
    """D1. Merge the user's values with config.defaults. Record which defaults were used."""
    defaults = cfg.section("defaults")
    given = trip.get("user_values", {})
    limits = dict(defaults)
    used = [k for k in defaults if f"defaults.{k}" not in given]
    limits["checked_bags_per_traveler"] = trip.get("checked_bags", limits["checked_bags_per_traveler"])
    if "checked_bags" in trip and "checked_bags_per_traveler" in used:
        used.remove("checked_bags_per_traveler")
    if trip.get("nearby_hubs"):
        limits["nearby_hub_acceptable"] = True
        if "nearby_hub_acceptable" in used:
            used.remove("nearby_hub_acceptable")
    # A minimum above the maximum would remove every stopover. The value that the user gave wins.
    lo, hi = limits["stopover_nights_min"], limits["stopover_nights_max"]
    if lo > hi:
        if "stopover_nights_max" in used:
            limits["stopover_nights_max"] = lo
        elif "stopover_nights_min" in used:
            limits["stopover_nights_min"] = hi
        else:
            raise ValueError(f"stopover_nights_min {lo} is more than stopover_nights_max {hi}")
    limits["defaults_used"] = used
    return limits


def budget(cfg: Config, credits: float) -> dict:
    b = cfg.section("budget")
    total = math.floor(credits)
    units = {
        "wave1": math.floor(total * b["wave1_share"]),
        "wave2": math.floor(total * b["wave2_share"]),
        "wave3": math.floor(total * b["wave3_share"]),
    }
    units["reserve"] = total - sum(units.values())
    return {"credits": credits, "total": total, "units": units}


def spent(state: dict, wave: str) -> float:
    return sum(s["cost"] for s in state["searches"]
               if s["wave"] == wave and s["status"] != "cut")


# ---------------------------------------------------------------- D2


@rule("D2")
def d2_segments(cfg: Config, trip: dict, airports: Airports) -> tuple[list[dict], list[str]]:
    """D2. Date the segments. Returns (segments, problems)."""
    problems: list[str] = []
    regions = trip["regions"]
    buffer_before = trip.get("user_values", {}).get(
        "defaults.buffer_before_event_days", cfg("defaults.buffer_before_event_days"))
    buffer_after = trip.get("user_values", {}).get(
        "defaults.buffer_after_event_days", cfg("defaults.buffer_after_event_days"))
    events = trip.get("fixed_events", [])
    first_events = [e for e in events if e.get("region", 0) == 0]
    if first_events:
        arrive_first = min(d(e["date"]) for e in first_events) - timedelta(days=buffer_before)
    elif trip.get("start_date"):
        arrive_first = d(trip["start_date"])
    else:
        raise ValueError("trip needs fixed_events for region 0 or a start_date")

    arrivals, leaves = [], []
    cur = arrive_first
    for r in regions:
        arrivals.append(cur)
        cur = cur + timedelta(days=int(r["days"]))
        leaves.append(cur)
    for e in events:
        k = e.get("region", 0)
        latest = d(e["date"]) - timedelta(days=buffer_before)
        if arrivals[k] > latest:
            problems.append(f"region {k} arrival {arrivals[k]} is after the last day for event "
                            f"'{e.get('name', '')}' ({latest})")
        earliest = d(e["date"]) + timedelta(days=buffer_after)
        if leaves[k] < earliest:
            problems.append(f"region {k} departure {leaves[k]} is before the first day to leave after event "
                            f"'{e.get('name', '')}' ({earliest})")
    if trip.get("travel_window"):
        lo, hi = d(trip["travel_window"][0]), d(trip["travel_window"][1])
        if arrive_first - timedelta(days=cfg("dates.max_journey_days")) < lo or leaves[-1] > hi:
            problems.append("the region days do not fit in the travel window")

    home = trip["home"]
    long_km = cfg("triggers.long_haul_min_km")
    max_journey = cfg("dates.max_journey_days")
    segs = []
    out_long = airports.distance_km(home, regions[0]["entry"]) > long_km
    segs.append({
        "id": "out", "direction": "outbound", "from": home, "to": regions[0]["entry"],
        "date_from": iso(arrive_first - timedelta(days=max_journey if out_long else 0)),
        "date_to": iso(arrive_first - timedelta(days=1 if out_long else 0)),
        "arrive_by": iso(arrive_first), "long_haul": out_long, "gateway_slot": True,
    })
    for k in range(len(regions) - 1):
        a, b = regions[k]["exit"], regions[k + 1]["entry"]
        if a == b or airports.city(a) == airports.city(b):
            continue
        segs.append({
            "id": f"int{k + 1}", "direction": "internal", "from": a, "to": b,
            "date_from": iso(leaves[k]), "date_to": iso(leaves[k]),
            "arrive_by": iso(leaves[k]), "long_haul": airports.distance_km(a, b) > long_km,
            "gateway_slot": False,
        })
    last = regions[-1]["exit"]
    segs.append({
        "id": "ret", "direction": "return", "from": last, "to": home,
        "date_from": iso(leaves[-1]), "date_to": iso(leaves[-1]), "arrive_by": None,
        "long_haul": airports.distance_km(last, home) > long_km, "gateway_slot": True,
    })
    return segs, problems


# ---------------------------------------------------------------- D3


@rule("D3")
def d3_heuristics(cfg: Config, state: dict, airports: Airports) -> list[dict]:
    """D3. Heuristics whose trigger is true from the trip shape (before any search)."""
    trip, limits = state["trip"], state["limits"]
    out = []
    for i, r in enumerate(trip["regions"]):
        if r["entry"] != r["exit"] and airports.distance_km(r["entry"], r["exit"]) > cfg("triggers.open_jaw_min_km"):
            out.append({"id": "S1", "why": f"region {i} enters at {r['entry']} and leaves from {r['exit']}"})
    if any(s["long_haul"] for s in state["segments"] if s["direction"] != "internal"):
        out.append({"id": "P1", "why": "one-way segment longer than config.triggers.long_haul_min_km"})
    if trip.get("nearby_hubs"):
        out.append({"id": "P3", "why": "the user accepts nearby hubs " + ", ".join(trip["nearby_hubs"])})
    if limits["checked_bags_per_traveler"] > 0:
        out.append({"id": "P4", "why": "the party needs checked bags"})
    out.append({"id": "P5", "why": "always"})
    if trip.get("fixed_events"):
        out.append({"id": "C3", "why": "the trip has a fixed event"})
    if limits["separate_tickets_acceptable"]:
        out.append({"id": "R1", "why": "separate tickets are acceptable"})
    return out


# ---------------------------------------------------------------- search records


def search_record(state: dict, cfg: Config, *, wave: str, purpose: str, segment: str, tool: str,
                  args: dict, rule: str, **extra) -> dict:
    n = len(state["searches"]) + 1
    trip = state["trip"]
    if tool == "search_flights":
        args = {
            "adults": trip.get("party", {}).get("adults", 1),
            "children": trip.get("party", {}).get("children", 0),
            "infants": trip.get("party", {}).get("infants", 0),
            "currency": trip.get("currency", cfg("currency")),
            "checked_bags": state["limits"]["checked_bags_per_traveler"],
            "response_mode": cfg("search.response_mode"),
            **args,
        }
        cost = cfg("search.cost_per_search")
    else:
        args = {"currency": trip.get("currency", cfg("currency")), **args}
        cost = cfg("search.cost_per_probe")
    rec = {"id": f"S{n}", "wave": wave, "purpose": purpose, "segment": segment, "rule": rule,
           "tool": tool, "args": args, "cost": cost, "status": "planned", "retries": 0, **extra}
    state["searches"].append(rec)
    return rec


def _window_args(frm: str, to: str, date_from: str, date_to: str) -> dict:
    args = {"origin": frm, "destination": to, "date_from": date_from}
    if date_to != date_from:
        args["date_to"] = date_to
    return args


@rule("D4")
def d4_wave1(cfg: Config, state: dict) -> list[dict]:
    """D4. Wave 1: baselines, nearby-hub fares, internal segments, gateway probes."""
    trip = state["trip"]
    new = []
    for seg in state["segments"]:
        purpose = {"outbound": "baseline_out", "return": "baseline_ret", "internal": "internal"}[seg["direction"]]
        new.append(search_record(state, cfg, wave="1", purpose=purpose, segment=seg["id"],
                                 tool="search_flights", rule="D4",
                                 args=_window_args(seg["from"], seg["to"], seg["date_from"], seg["date_to"])))
    out = next(s for s in state["segments"] if s["id"] == "out")
    hubs = trip.get("nearby_hubs", [])[: cfg("nearby_hubs.max_count")]
    for hub in hubs:
        new.append(search_record(state, cfg, wave="1", purpose="hub_longhaul", segment="out",
                                 tool="search_flights", rule="P3", hub=hub,
                                 args=_window_args(hub, out["to"], out["date_from"], out["date_to"])))
    if cfg("gateways.probe_enabled") and state["limits"]["separate_tickets_acceptable"]:
        ret = next(s for s in state["segments"] if s["id"] == "ret")
        for place in trip.get("gateway_probe_places", []):
            new.append(search_record(state, cfg, wave="1", purpose="probe", segment="out",
                                     tool="explore_destinations", rule="D5",
                                     args={"origin": out["to"], "place": place, "date_from": out["arrive_by"]}))
            new.append(search_record(state, cfg, wave="1", purpose="probe", segment="ret",
                                     tool="explore_destinations", rule="D5",
                                     args={"origin": ret["from"], "place": place, "date_from": ret["date_from"]}))
    return new


# ---------------------------------------------------------------- D7


CUT_ORDER = ["gateway", "day_test", "direction_test"]


@rule("D7")
def d7_cut(state: dict, wave: str) -> list[str]:
    """D7. Cut planned searches in a wave until the wave fits its share. Returns cut ids."""
    units = state["budget"]["units"]["wave" + wave[0]]
    cut = []
    for kind in CUT_ORDER:
        while spent(state, wave) > units:
            cands = [s for s in state["searches"]
                     if s["wave"] == wave and s["status"] == "planned" and s.get("cut_class") == kind]
            if not cands:
                break
            # Gateway searches come in pairs; cut the last candidate's searches together.
            last = cands[-1]
            group = [s for s in cands if s.get("gateway") == last.get("gateway")] if kind == "gateway" else [last]
            for s in group:
                s["status"] = "cut"
                cut.append(s["id"])
    return cut


# ---------------------------------------------------------------- ingest


@rule("D8")
def option_filters(cfg: Config, state: dict, seg: dict, opt: dict) -> list[str]:
    """Hard limits that remove one option (Phase 2 step 6). Returns the reasons."""
    limits = state["limits"]
    why = []
    connections = max(len(opt["stops"]), len(opt.get("legs", [])) - 1)
    if connections > limits["max_connections_per_segment"]:
        why.append(f"{connections} connections > max_connections_per_segment")
    if opt["separate_tickets"] and not limits["separate_tickets_acceptable"]:
        why.append("separate tickets not acceptable")
    if not limits["night_arrivals_acceptable"] and is_night_arrival(cfg, opt["arrive"]):
        why.append("night arrival not acceptable")
    for st in opt.get("self_transfers", []):
        if st["gap_min"] < cfg("connections.separate_min_hours") * 60:
            why.append(f"self-transfer at {st['arrive_airport']} shorter than separate_min_hours")
    if seg.get("arrive_by") and opt.get("_role_end") and d(opt["arrive"]) > d(seg["arrive_by"]):
        why.append(f"arrives {opt['arrive'][:10]}, after {seg['arrive_by']}")
    return why


def is_night_arrival(cfg: Config, arrive: str) -> bool:
    return in_time_range(hhmm(arrive), cfg("times.night_arrival_start"), cfg("times.night_arrival_end"))


def is_midnight_departure(cfg: Config, depart: str) -> bool:
    return "00:00" <= hhmm(depart) <= cfg("times.midnight_departure_end")


def ingest_results(cfg: Config, state: dict, search: dict, parsed: dict, start: dict | None) -> dict:
    """Add the options of one search to the state. Returns a summary for the CLI."""
    airports = airports_for(state)
    seg = next(s for s in state["segments"] if s["id"] == search["segment"])
    summary = {"search": search["id"], "added": 0, "removed": 0, "retry": None, "facts": []}
    if start:
        search["letsfg_search_id"] = start.get("search_id")
        if start.get("calendar"):
            search["calendar"] = start["calendar"]
            search["calendar_currency"] = start["calendar_currency"]
            search["day_chosen"] = start.get("day_chosen")
            frm, to = d(search["args"]["date_from"]), d(search["args"].get("date_to", search["args"]["date_from"]))
            missing = [iso(frm + timedelta(days=i)) for i in range((to - frm).days + 1)
                       if iso(frm + timedelta(days=i)) not in start["calendar"]]
            if missing:
                fact = {"rule": "C1", "search": search["id"],
                        "text": f"{search['args']['origin']}→{search['args']['destination']}: no calendar price on "
                                + ", ".join(missing)}
                state["service_facts"].append(fact)
                summary["facts"].append(fact["text"])

    if parsed["status"] == "empty":
        search["status"] = "empty"
        summary["retry"] = d13_retry(cfg, state, search, airports)
        return summary
    if parsed["status"] != "ok":
        search["status"] = "unreadable"
        summary["error"] = "no offers could be read; check the saved file"
        return summary

    search["status"] = "done"
    search["usual_price"] = parsed.get("usual_price")
    # The end of a role decides if arrive_by applies: only legs that arrive in the first region.
    role_end = search["purpose"] in ("baseline_out", "hub_longhaul", "gw_out_2")
    for raw in parsed["offers"]:
        opt = dict(raw)
        opt["id"] = f"{search['id']}.{raw['rank']}"
        opt["search"] = search["id"]
        opt["segment"] = search["segment"]
        opt["purpose"] = search["purpose"]
        opt["gateway"] = search.get("gateway")
        opt["hub"] = search.get("hub")
        opt["estimate"] = False
        opt["_role_end"] = role_end
        reasons = option_filters(cfg, state, seg, opt)
        opt["removed"] = reasons
        del opt["_role_end"]
        state["options"].append(opt)
        if reasons:
            summary["removed"] += 1
            continue
        summary["added"] += 1
        if is_midnight_departure(cfg, opt["depart"]):
            ticket = d(opt["depart"])
            fact = {"rule": "C2", "option": opt["id"],
                    "text": f"{opt['id']} {opt['origin']}→{opt['destination']}: ticket date {ticket}, "
                            f"leaves the night of {ticket - timedelta(days=1)}"}
            state["service_facts"].append(fact)
        for want, got in ((search["args"]["origin"], opt["origin"]), (search["args"]["destination"], opt["destination"])):
            if want != got and want in airports and got in airports and same_city(cfg, airports, want, got):
                state["service_facts"].append({"rule": "R2", "option": opt["id"],
                                               "text": f"{opt['id']} uses {got} for {want}"})
    return summary


@rule("D9")
def same_city(cfg: Config, airports: Airports, a: str, b: str) -> bool:
    """D9. Same city code, or closer than config.airports.same_city_max_km."""
    if a == b:
        return True
    try:
        if airports.city(a) == airports.city(b):
            return True
        return airports.distance_km(a, b) < cfg("airports.same_city_max_km")
    except UnknownAirport:
        return False


@rule("D13")
def d13_retry(cfg: Config, state: dict, search: dict, airports: Airports) -> str | None:
    """D13. Plan one more try of an empty search, or record a gap."""
    tries = search.get("retries", 0)
    root = search.get("retry_of", search["id"])
    if tries >= cfg("retry.max_retries") or search["tool"] != "search_flights":
        state["gaps"].append({"search": root, "route": f"{search['args']['origin']}→{search['args']['destination']}",
                              "date": search["args"]["date_from"]})
        return None
    reserve_left = state["budget"]["units"]["reserve"] - spent(state, "R")
    if reserve_left < search["cost"]:
        state["gaps"].append({"search": root, "route": f"{search['args']['origin']}→{search['args']['destination']}",
                              "date": search["args"]["date_from"], "note": "no reserve for a retry"})
        return None
    args = dict(search["args"])
    change = None
    for key in ("origin", "destination"):
        main = airports.main_airport_for_city(args[key]) if args[key] not in airports else None
        if main is None and args[key] in airports:
            row = airports.get(args[key])
            if row["city_code"] == args[key] and row["iata"] != args[key]:
                main = row["iata"]
        if main and main != args[key]:
            change = f"{key} {args[key]} → {main}"
            args[key] = main
            break
    if change is None:
        shift = cfg("retry.date_shift_days")
        for key in ("date_from", "date_to"):
            if key in args:
                args[key] = iso(d(args[key]) + timedelta(days=shift))
        change = f"date +{shift} day"
    clean = {k: args[k] for k in ("origin", "destination", "date_from", "date_to") if k in args}
    extra = {k: v for k, v in search.items() if k in ("gateway", "hub", "cut_class")}
    rec = search_record(state, cfg, wave="R", purpose=search["purpose"], segment=search["segment"],
                        tool="search_flights", rule="D13", args=clean, retry_of=root,
                        **extra)
    rec["retries"] = tries + 1
    return f"{rec['id']}: {change}"


def ingest_probe(cfg: Config, state: dict, search: dict, parsed: dict) -> dict:
    search["status"] = "done" if parsed["places"] else "empty"
    keep = parsed["places"][: cfg("gateways.probe_max_results")]
    for p in keep:
        state["probes"].append({**p, "from": parsed.get("origin") or search["args"]["origin"],
                                "segment": search["segment"], "search": search["id"], "estimate": True})
    if not keep:
        state["gaps"].append({"search": search["id"], "route": f"probe from {search['args']['origin']}",
                              "date": search["args"].get("date_from")})
    return {"search": search["id"], "places": len(keep)}


# ---------------------------------------------------------------- D6, D5, D14


def good_options(state: dict, purpose: str, segment: str | None = None) -> list[dict]:
    return [o for o in state["options"] if o["purpose"] == purpose and not o["removed"]
            and (segment is None or o["segment"] == segment)]


@rule("D6")
def d6_gateway_scan(cfg: Config, state: dict, airports: Airports) -> dict:
    """D6. Decide per direction if the gateway scan is worth doing."""
    limits = state["limits"]
    result = {}
    for seg_id, purpose in (("out", "baseline_out"), ("ret", "baseline_ret")):
        seg = next(s for s in state["segments"] if s["id"] == seg_id)
        reasons = []
        if not limits["separate_tickets_acceptable"]:
            result[seg_id] = {"scan": False, "reasons": ["separate tickets not acceptable"]}
            continue
        if limits["stopover_has_own_value"]:
            reasons.append("the user wants a stopover for its own value")
        base = good_options(state, purpose, seg_id)
        if not base:
            reasons.append("no baseline option agrees with the hard limits")
        else:
            cheapest = min(o["price"] for o in base)
            km = airports.distance_km(seg["from"], seg["to"])
            limit = cfg("gateways.scan_price_per_km") * km
            if cheapest > limit:
                reasons.append(f"baseline {cheapest:.0f} > {cfg('gateways.scan_price_per_km')}/km × {km:.0f} km = {limit:.0f}")
        result[seg_id] = {"scan": bool(reasons), "reasons": reasons or ["no D6 condition is true"],
                          "baseline": min((o["price"] for o in base), default=None)}
    return result


@rule("D5")
def d5_candidates(cfg: Config, state: dict, airports: Airports, seg_id: str) -> dict:
    """D5. Ordered gateway candidates for one direction (before the N cut)."""
    trip = state["trip"]
    seg = next(s for s in state["segments"] if s["id"] == seg_id)
    home = trip["home"]
    dest = seg["to"] if seg_id == "out" else seg["from"]
    purpose = "baseline_out" if seg_id == "out" else "baseline_ret"

    probes = sorted((p for p in state["probes"] if p["segment"] == seg_id),
                    key=lambda p: (p["price"] is None, p["price"] or 0))
    probe_dist = {p["iata"]: p.get("distance_km") for p in probes}
    base = sorted(good_options(state, purpose, seg_id), key=lambda o: o["price"])
    base = base[: cfg("gateways.baseline_options_scanned")]
    conn = Counter(code for o in base for code in dict.fromkeys(o["stops"]))
    conn_order = [c for c, _ in sorted(conn.items(), key=lambda kv: (-kv[1], kv[0]))]
    probe_codes = [p["iata"] for p in probes]

    ordered: list[tuple[str, str]] = []
    ordered += [(g, "preferred") for g in trip.get("preferred_gateways", [])]
    ordered += [(g, "probe+baseline") for g in probe_codes if g in conn]
    ordered += [(g, "probe") for g in probe_codes if g not in conn]
    ordered += [(g, "baseline connection") for g in conn_order if g not in probe_codes]

    exclude = {home, *trip.get("nearby_hubs", [])}
    for r in trip["regions"]:
        exclude |= {r["entry"], r["exit"]}
    home_dest = airports.distance_km(home, dest)
    seen, keep, dropped, missing = set(), [], [], []
    for code, source in ordered:
        if code in seen:
            continue
        seen.add(code)
        if code in exclude:
            dropped.append({"iata": code, "why": "home, nearby hub or region airport"})
            continue
        try:
            g_dest = airports.distance_km(code, dest)
        except UnknownAirport:
            g_dest = probe_dist.get(code)
            if g_dest is None:
                missing.append(code)
                continue
        ratio = g_dest / home_dest
        if ratio > cfg("gateways.max_distance_ratio"):
            dropped.append({"iata": code, "why": f"distance ratio {ratio:.2f} > max_distance_ratio"})
            continue
        keep.append({"iata": code, "source": source, "ratio": round(ratio, 3)})
    return {"candidates": keep, "dropped": dropped, "missing_airports": missing}


def gateway_searches(cfg: Config, state: dict, seg_id: str, g: str) -> list[dict]:
    """The 2 searches for one gateway (D5 step 6), with dates from D2."""
    trip, limits = state["trip"], state["limits"]
    seg = next(s for s in state["segments"] if s["id"] == seg_id)
    home = trip["home"]
    nights_max = limits["stopover_nights_max"]
    max_journey = cfg("dates.max_journey_days")
    new = []
    if seg_id == "out":
        arrive_by = d(seg["arrive_by"])
        a2 = cfg("dates.arrival_search_days")
        leg2_from, leg2_to = arrive_by - timedelta(days=a2 - 1), arrive_by
        leg1_from = leg2_from - timedelta(days=nights_max + max_journey)
        leg1_to = leg2_to - timedelta(days=1)
        new.append(search_record(state, cfg, wave="2", purpose="gw_out_1", segment="out", tool="search_flights",
                                 rule="D5", gateway=g, cut_class="gateway",
                                 args=_window_args(home, g, iso(leg1_from), iso(leg1_to))))
        new.append(search_record(state, cfg, wave="2", purpose="gw_out_2", segment="out", tool="search_flights",
                                 rule="D5", gateway=g, cut_class="gateway",
                                 args=_window_args(g, seg["to"], iso(leg2_from), iso(leg2_to))))
    else:
        leave = d(seg["date_from"])
        new.append(search_record(state, cfg, wave="2", purpose="gw_ret_1", segment="ret", tool="search_flights",
                                 rule="D5", gateway=g, cut_class="gateway",
                                 args=_window_args(seg["from"], g, iso(leave), iso(leave))))
        new.append(search_record(state, cfg, wave="2", purpose="gw_ret_2", segment="ret", tool="search_flights",
                                 rule="D5", gateway=g, cut_class="gateway",
                                 args=_window_args(g, home, iso(leave), iso(leave + timedelta(days=nights_max)))))
    return new


@rule("D4")
def plan_wave2(cfg: Config, state: dict) -> dict:
    """Step 2b: D6, D5, and the Wave 2 search list (with D7)."""
    airports = airports_for(state)
    decision = d6_gateway_scan(cfg, state, airports)
    out: dict[str, Any] = {"d6": decision, "d5": {}, "searches": [], "cut": [], "positioning": []}

    # P3 positioning flights for the best nearby-hub options (one per hub).
    for hub in state["trip"].get("nearby_hubs", []):
        opts = sorted((o for o in good_options(state, "hub_longhaul", "out") if o.get("hub") == hub),
                      key=lambda o: o["price"])
        if opts and not any(s["purpose"] == "positioning" and s.get("hub") == hub for s in state["searches"]):
            day = opts[0]["depart"][:10]
            rec = search_record(state, cfg, wave="2", purpose="positioning", segment="out", tool="search_flights",
                                rule="P3", hub=hub, args=_window_args(state["trip"]["home"], hub, day, day))
            out["positioning"].append(rec["id"])
            out["searches"].append(rec)

    per = cfg("gateways.searches_per_gateway") * cfg("search.cost_per_search")
    room = state["budget"]["units"]["wave2"] - spent(state, "2")
    lists = {}
    for seg_id in ("out", "ret"):
        if decision[seg_id]["scan"]:
            lists[seg_id] = d5_candidates(cfg, state, airports, seg_id)
            out["d5"][seg_id] = lists[seg_id]
    already = {(s["segment"], s.get("gateway")) for s in state["searches"] if s.get("gateway")}
    # Take candidates alternately from each direction, in D5 order, while the budget allows.
    queues = {k: [c["iata"] for c in v["candidates"]] for k, v in lists.items()}
    while room >= per and any(queues.values()):
        for seg_id in ("out", "ret"):
            q = queues.get(seg_id)
            if not q or room < per:
                continue
            g = q.pop(0)
            if (seg_id, g) in already:
                continue
            out["searches"] += gateway_searches(cfg, state, seg_id, g)
            room -= per
    out["cut"] = d7_cut(state, "2")
    return out


@rule("D14")
def d14_carrier_hubs(cfg: Config, state: dict) -> list[dict]:
    """D14. After Wave 2: add a carrier hub as a gateway if it shows up in cheap gateway → destination fares."""
    airports = airports_for(state)
    per = cfg("gateways.searches_per_gateway") * cfg("search.cost_per_search")
    room = state["budget"]["units"]["wave2"] - spent(state, "2")
    if room < cfg("carrier_hub.min_searches_left") * cfg("search.cost_per_search"):
        return []
    have = {s.get("gateway") for s in state["searches"] if s.get("gateway")}
    trip = state["trip"]
    exclude = {trip["home"], *trip.get("nearby_hubs", [])} | {r["entry"] for r in trip["regions"]} | {
        r["exit"] for r in trip["regions"]}
    new = []
    for purpose, seg_id in (("gw_out_2", "out"), ("gw_ret_1", "ret")):
        opts = sorted(good_options(state, purpose, seg_id), key=lambda o: o["price"])
        for o in opts[: cfg("carrier_hub.top_options")]:
            for hub in o["stops"]:
                if hub in have or hub in exclude or room < per:
                    continue
                if hub not in airports:
                    continue
                new += gateway_searches(cfg, state, seg_id, hub)
                for s in new[-2:]:
                    s["rule"] = "D14"
                have.add(hub)
                room -= per
    return new


def wave3_searches(cfg: Config, state: dict) -> list[dict]:
    """Phase 4b. Exact-date searches for finalist options whose price is an estimate."""
    new = []
    have = {(s["args"].get("origin"), s["args"].get("destination"), s["args"].get("date_from"))
            for s in state["searches"] if s["wave"] == "3"}
    for plan in state["finalists"]:
        for oid in plan["options"]:
            o = option_by_id(state, oid)
            if not o.get("estimate"):
                continue
            key = (o["origin"], o["destination"], o["depart"][:10])
            if key in have:
                continue
            have.add(key)
            new.append(search_record(state, cfg, wave="3", purpose=o["purpose"], segment=o["segment"],
                                     tool="search_flights", rule="P5", gateway=o.get("gateway"),
                                     args=_window_args(o["origin"], o["destination"], key[2], key[2])))
    return new


def option_by_id(state: dict, oid: str) -> dict:
    for o in state["options"]:
        if o["id"] == oid:
            return o
    raise KeyError(oid)
