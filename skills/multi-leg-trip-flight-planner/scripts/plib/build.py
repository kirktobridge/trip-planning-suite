"""Phase 3 and 4a: build routes and plans, apply D8-D12, and choose the next step (D15)."""

from __future__ import annotations

import itertools
from datetime import date, datetime, timedelta

from .config import Config
from .registry import rule
from .geo import Airports
from .rules import (airports_for, d, good_options, hhmm, in_time_range, is_midnight_departure,
                    is_night_arrival, option_by_id, same_city, travelers)


def _dt(s: str) -> datetime:
    return datetime.fromisoformat(s)


# ---------------------------------------------------------------- per-option costs


@rule("D10")
def bag_fee(cfg: Config, state: dict, opt: dict) -> tuple[float, bool]:
    """P4 and D10. Bag fee for one traveler on one option, and whether it is an estimate."""
    bags = state["limits"]["checked_bags_per_traveler"]
    if bags <= 0 or opt.get("bags_checked_included") is True:
        return 0.0, False
    return float(cfg("bags.unknown_fee_per_bag_per_segment") * bags), True


@rule("D8")
def option_flags(cfg: Config, opt: dict) -> dict:
    """D8 flags that one option carries by itself."""
    f = {"short_buffers": 0, "night_arrivals": 0, "flags": [], "remove": []}
    lo, safe = cfg("connections.separate_min_hours") * 60, cfg("connections.separate_safe_hours") * 60
    for st in opt.get("self_transfers", []):
        gap = st["gap_min"]
        night_between = bool(st["arrive"] and st["depart"] and st["arrive"][:10] != st["depart"][:10])
        if st["arrive_airport"] != st["depart_airport"] and gap < cfg("connections.separate_min_hours_airport_change") * 60:
            f["remove"].append(f"self-transfer with airport change at {st['arrive_airport']} shorter than "
                               "separate_min_hours_airport_change")
        elif gap < lo:
            f["remove"].append(f"self-transfer at {st['arrive_airport']} shorter than separate_min_hours")
        elif gap <= safe and not night_between:
            f["short_buffers"] += 1
            f["flags"].append(f"separate tickets, short buffer ({gap // 60}h{gap % 60:02d}) at {st['arrive_airport']}")
    if is_night_arrival(cfg, opt["arrive"]):
        f["night_arrivals"] += 1
        f["flags"].append(f"night arrival {hhmm(opt['arrive'])} at {opt['destination']}")
    long_lay = cfg("times.long_layover_hours") * 60
    if not opt.get("self_transfers"):
        for code, mins in zip(opt["stops"], opt["layovers_min"]):
            if mins > long_lay:
                f["flags"].append(f"long layover {mins // 60}h{mins % 60:02d} at {code}")
    if is_midnight_departure(cfg, opt["depart"]):
        ticket = d(opt["depart"])
        f["flags"].append(f"departs {hhmm(opt['depart'])}: ticket date {ticket}, leaves the night of "
                          f"{ticket - timedelta(days=1)}")
    return f


# ---------------------------------------------------------------- routes


def _new_route(slot: str, kind: str, options: list[dict]) -> dict:
    return {"slot": slot, "kind": kind, "options": [o["id"] for o in options], "gateway": None,
            "price": 0.0, "bag_fees": 0.0, "hotel": 0.0, "transfer": 0.0, "estimate_amount": 0.0,
            "travel_min": 0, "stopover_min": 0, "nights": 0, "separate_tickets": 0,
            "short_buffers": 0, "night_arrivals": 0, "flags": [], "remove": [],
            "depart": options[0]["depart"], "arrive": options[-1]["arrive"], "transfer_hours": 0.0}


def _add_option(cfg: Config, state: dict, route: dict, opt: dict) -> None:
    fee, est = bag_fee(cfg, state, opt)
    route["price"] += opt["price"]
    route["bag_fees"] += fee
    if est:
        route["estimate_amount"] += fee
        route["flags"].append(f"bag fee estimate on {opt['id']} (D10)")
    if opt.get("estimate"):
        route["estimate_amount"] += opt["price"]
        route["flags"].append(f"price estimate on {opt['id']}")
    route["separate_tickets"] += len(opt.get("self_transfers", []))
    f = option_flags(cfg, opt)
    for k in ("short_buffers", "night_arrivals"):
        route[k] += f[k]
    route["flags"] += f["flags"]
    route["remove"] += f["remove"]


@rule("D8", "D9")
def _junction(cfg: Config, state: dict, airports: Airports, route: dict, a: dict, b: dict) -> bool:
    """D8 and D9 for the change between two separate tickets a → b. False if b cannot follow a."""
    limits = state["limits"]
    if not same_city(cfg, airports, a["destination"], b["origin"]):
        return False
    gap = int((_dt(b["depart"]) - _dt(a["arrive"])).total_seconds() // 60)
    if gap <= 0:
        return False
    nights = (d(b["depart"]) - d(a["arrive"])).days
    if nights > limits["stopover_nights_max"]:
        return False
    route["separate_tickets"] += 1
    change = a["destination"] != b["origin"]
    if change:
        tv = travelers(state["trip"])
        route["transfer"] += cfg("airports.transfer_cost_per_traveler")
        route["transfer_hours"] += cfg("airports.transfer_hours")
        route["flags"].append(f"airport change {a['destination']}→{b['origin']} (+{cfg('airports.transfer_hours')}h)")
        if gap < cfg("connections.separate_min_hours_airport_change") * 60:
            route["remove"].append("airport change with a short separate-ticket connection")
    if gap < cfg("connections.separate_min_hours") * 60:
        route["remove"].append(f"separate-ticket connection {gap} min < separate_min_hours")
    elif gap <= cfg("connections.separate_safe_hours") * 60 and nights == 0:
        route["short_buffers"] += 1
        route["flags"].append(f"separate tickets, short buffer ({gap // 60}h{gap % 60:02d}) at {a['destination']}")
    if nights > 0:
        route["nights"] += nights
        route["stopover_min"] += gap
        own = limits["stopover_nights_max"] if limits["stopover_has_own_value"] else 0
        route["hotel"] += max(0, nights - own) * limits["hotel_per_traveler_per_night"]
    else:
        route["travel_min"] += gap
    return True


def build_routes(cfg: Config, state: dict) -> dict[str, list[dict]]:
    """All routes for each slot (out, int*, ret), with D8-D10 applied."""
    airports = airports_for(state)
    limits = state["limits"]
    slots: dict[str, list[dict]] = {}
    for seg in state["segments"]:
        sid = seg["id"]
        routes = []
        base_purpose = {"outbound": "baseline_out", "return": "baseline_ret", "internal": "internal"}[seg["direction"]]
        for o in good_options(state, base_purpose, sid):
            r = _new_route(sid, "single", [o])
            _add_option(cfg, state, r, o)
            r["travel_min"] += o["duration_min"]
            routes.append(r)
        if sid == "out":
            # P3: positioning flight + long haul from a nearby hub.
            for lh in good_options(state, "hub_longhaul", "out"):
                for pos in good_options(state, "positioning", "out"):
                    if pos.get("hub") != lh.get("hub"):
                        continue
                    r = _new_route(sid, "nearby hub", [pos, lh])
                    r["gateway"] = lh["hub"]
                    if not _junction(cfg, state, airports, r, pos, lh):
                        continue
                    for o in (pos, lh):
                        _add_option(cfg, state, r, o)
                        r["travel_min"] += o["duration_min"]
                    routes.append(r)
        if seg["direction"] in ("outbound", "return"):
            p1, p2 = ("gw_out_1", "gw_out_2") if sid == "out" else ("gw_ret_1", "gw_ret_2")
            for a in good_options(state, p1, sid):
                for b in good_options(state, p2, sid):
                    if a.get("gateway") != b.get("gateway"):
                        continue
                    r = _new_route(sid, "gateway", [a, b])
                    r["gateway"] = a["gateway"]
                    if not _junction(cfg, state, airports, r, a, b):
                        continue
                    if 0 < r["nights"] < limits["stopover_nights_min"]:  # A same-day connection is not a stopover
                        r["remove"].append(f"stopover nights {r['nights']} < stopover_nights_min")
                    for o in (a, b):
                        _add_option(cfg, state, r, o)
                        r["travel_min"] += o["duration_min"]
                    routes.append(r)
        max_min = limits["max_travel_hours_per_direction"] * 60
        for r in routes:
            if seg["direction"] != "internal" and r["travel_min"] > max_min:
                r["remove"].append(f"travel hours {r['travel_min'] / 60:.1f} > max_travel_hours_per_direction")
            if seg.get("arrive_by") and d(r["arrive"]) > d(seg["arrive_by"]):
                r["remove"].append(f"arrives {r['arrive'][:10]}, after {seg['arrive_by']}")
            if not limits["night_arrivals_acceptable"] and r["night_arrivals"]:
                r["remove"].append("night arrival not acceptable")
            r["partial"] = partial_cost(cfg, state, r)
        slots[sid] = routes
    return slots


# ---------------------------------------------------------------- D11, D12


@rule("D11")
def partial_cost(cfg: Config, state: dict, r: dict) -> float:
    """D11 for one route, without the '− fastest plan' constant (it is the same for all plans)."""
    tv = state["limits"]["time_value_per_traveler_per_hour"]
    hours = r["travel_min"] / 60 + r["transfer_hours"]
    return (r["price"] + r["bag_fees"] + r["hotel"] + r["transfer"] + tv * hours
            + cfg("score.penalty_short_buffer") * r["short_buffers"]
            + cfg("score.penalty_night_arrival") * r["night_arrivals"]
            + cfg("score.estimate_uncertainty") * r["estimate_amount"])


def leave_days(start: date, end: date) -> int:
    """Weekdays from start to end, both included."""
    n, cur = 0, start
    while cur <= end:
        if cur.weekday() < 5:
            n += 1
        cur += timedelta(days=1)
    return n


@rule("D11")
def build_plans(cfg: Config, state: dict) -> dict:
    """Phase 3: combine routes into plans, score them (D11), order them and choose finalists (D12)."""
    slots = build_routes(cfg, state)
    limits = state["limits"]
    k = cfg("build.top_per_slot")
    order = [s["id"] for s in state["segments"]]
    kept = {}
    empty = []
    for sid in order:
        ok = sorted((r for r in slots[sid] if not r["remove"]), key=lambda r: r["partial"])
        kept[sid] = ok[:k]
        if not ok:
            empty.append(sid)
    removed_routes = [{"slot": r["slot"], "options": r["options"], "why": r["remove"]}
                      for sid in order for r in slots[sid] if r["remove"]]
    if empty:
        return {"plans": [], "finalists": [], "empty_slots": empty, "removed_routes": removed_routes}

    tv = limits["time_value_per_traveler_per_hour"]
    fastest_hours = sum(min(r["travel_min"] / 60 + r["transfer_hours"] for r in kept[sid]) for sid in order)
    n_trav = travelers(state["trip"])
    plans = []
    for combo in itertools.product(*(kept[sid] for sid in order)):
        p = {
            "routes": combo,
            "options": [oid for r in combo for oid in r["options"]],
            "price": sum(r["price"] for r in combo),
            "bag_fees": sum(r["bag_fees"] for r in combo),
            "hotel": sum(r["hotel"] for r in combo),
            "transfer": sum(r["transfer"] for r in combo),
            "travel_hours": sum(r["travel_min"] / 60 + r["transfer_hours"] for r in combo),
            "stopover_hours": sum(r["stopover_min"] for r in combo) / 60,
            "separate_tickets": sum(r["separate_tickets"] for r in combo),
            "flags": [f for r in combo for f in r["flags"]],
            "remove": [],
        }
        p["total_per_traveler"] = p["price"] + p["bag_fees"] + p["hotel"] + p["transfer"]
        p["total_party"] = p["total_per_traveler"] * n_trav
        p["adjusted_cost"] = sum(r["partial"] for r in combo) - tv * fastest_hours
        p["leave_days"] = leave_days(d(combo[0]["depart"]), d(combo[-1]["arrive"]))
        cap = limits.get("leave_days_available")
        if cap is not None and p["leave_days"] > cap:
            p["remove"].append(f"{p['leave_days']} leave days > {cap}")
        p["name"] = plan_name(combo)
        plans.append(p)

    plans = [p for p in plans if not p["remove"]]
    ranked = d12_order(cfg, plans)
    for i, p in enumerate(ranked, start=1):
        p["rank"] = i
        p["routes"] = [{key: v for key, v in r.items() if key != "remove"} for r in p["routes"]]
    finalists = d12_finalists(cfg, ranked)
    return {"plans": ranked, "finalists": finalists, "empty_slots": [], "removed_routes": removed_routes}


def plan_name(routes) -> str:
    parts = []
    for r in routes:
        if r["kind"] == "gateway":
            parts.append(f"{r['slot']}: via {r['gateway']} ({r['nights']} night{'s' if r['nights'] != 1 else ''})")
        elif r["kind"] == "nearby hub":
            parts.append(f"{r['slot']}: from {r['gateway']}")
        else:
            parts.append(f"{r['slot']}: single ticket")
    return "; ".join(parts)


@rule("D12")
def d12_order(cfg: Config, plans: list[dict]) -> list[dict]:
    """D12 steps 1-2. Order by adjusted cost; inside a tie band, by separate tickets, hours, price."""
    plans = sorted(plans, key=lambda p: p["adjusted_cost"])
    tie = cfg("ranking.tie_ratio")
    out, i = [], 0
    while i < len(plans):
        j = i + 1
        while j < len(plans) and plans[j]["adjusted_cost"] <= plans[i]["adjusted_cost"] * (1 + tie):
            j += 1
        band = sorted(plans[i:j], key=lambda p: (p["separate_tickets"], p["travel_hours"], p["price"]))
        out += band
        i = j
    return out


@rule("D12")
def d12_finalists(cfg: Config, ranked: list[dict]) -> list[dict]:
    n = cfg("ranking.finalists")
    fin = ranked[:n]
    if len(ranked) > n and ranked[n]["adjusted_cost"] <= ranked[0]["adjusted_cost"] * (1 + cfg("ranking.extra_finalist_ratio")):
        fin.append(ranked[n])
    return fin


def ensure_min_finalists(cfg: Config, state: dict) -> list[dict]:
    """Phase 4a step 3. Add the next plans until config.ranking.min_finalists stay."""
    fin = list(state["finalists"])
    keys = {tuple(p["options"]) for p in fin}
    for p in state["plans"]:
        if len(fin) >= cfg("ranking.min_finalists"):
            break
        if tuple(p["options"]) not in keys:
            fin.append(p)
            keys.add(tuple(p["options"]))
    return fin


# ---------------------------------------------------------------- D15


@rule("D15")
def d15_next_step(cfg: Config, state: dict, today: date) -> str:
    fin = state["finalists"]
    if not fin:
        return "No plan agrees with the hard limits. Show the removed routes and ask which limit to change."
    for p in fin:
        for oid in p["options"]:
            if option_by_id(state, oid).get("estimate"):
                return "Confirm the price with more searches (a finalist has an estimate that you could not confirm)."
    if len(fin) >= 2 and fin[1]["adjusted_cost"] <= fin[0]["adjusted_cost"] * (1 + cfg("next_step.close_ratio")):
        return "Search more dates for the first two finalists (their adjusted costs are close)."
    first_departure = d(fin[0]["routes"][0]["depart"])
    if (first_departure - today).days > cfg("next_step.watch_min_days"):
        return "Watch the price of the first finalist (the first departure is far away)."
    return "Ask the user if they want to book the first finalist."
