#!/usr/bin/env python3
"""Command line for the deterministic steps of the multi-leg trip flight planner.

Usage (all commands take --state PATH, the trip state file):

  planner.py init      --trip trip_input.json --allowance allowance.json
  planner.py plan                      # D2, D3, D4: dated segments and the Wave 1 calls
  planner.py calls     [--wave 1]      # The tool calls that are still planned
  planner.py summary   --wave 1        # One short line for each search of a wave
  planner.py ingest    SEARCH_ID [--start FILE] [--results FILE] [--probe FILE]
  planner.py gateways                  # D6, D5, D7: Wave 2 calls (run again after Wave 2 for D14)
  planner.py build                     # Phase 3: plans, D11, D12; prints the table
  planner.py confirm                   # Phase 4a and the Wave 3 calls
  planner.py next      [--today YYYY-MM-DD]   # D15
  planner.py report                    # Table and notes for the deliverable
  planner.py airport-add CODE LAT LON [--city CITY] [--name NAME]
  planner.py status
  planner.py rules                     # Which code applies each decision rule (no --state needed)

Every command prints JSON or Markdown to stdout and saves the state file.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from plib import build as B  # noqa: E402
from plib import parse_letsfg as P  # noqa: E402
from plib import report as R  # noqa: E402
from plib import rules as D  # noqa: E402
from plib import state as S  # noqa: E402
from plib.geo import UnknownAirport  # noqa: E402


def out(obj) -> None:
    if isinstance(obj, str):
        print(obj)
    else:
        print(json.dumps(obj, indent=1, ensure_ascii=False, default=str))


def calls(state: dict, wave: str | None = None) -> list[dict]:
    cfg = D.config_for(state)
    res = []
    for s in state["searches"]:
        if s["status"] != "planned" or (wave and s["wave"] != wave):
            continue
        call = {"search": s["id"], "wave": s["wave"], "purpose": s["purpose"], "rule": s["rule"],
                "tool": s["tool"], "args": s["args"]}
        if s["tool"] == "search_flights":
            call["results_tool"] = "get_flight_results"
            call["results_args"] = {"wait_for_all": True, "response_mode": cfg("search.response_mode"),
                                    "max_results": cfg("search.max_results")}
        res.append(call)
    return res


def wave_summary(state: dict, wave: str) -> list[dict]:
    """One short line of data for each search in a wave (and its retries)."""
    ids = {s["id"] for s in state["searches"] if s["wave"] == wave}
    rows = []
    for s in state["searches"]:
        if s["id"] not in ids and s.get("retry_of") not in ids:
            continue
        opts = [o for o in state["options"] if o["search"] == s["id"]]
        good = [o for o in opts if not o["removed"]]
        rows.append({
            "search": s["id"], "purpose": s["purpose"], "status": s["status"],
            "route": f"{s['args'].get('origin')}→{s['args'].get('destination') or s['args'].get('place')}",
            "options": len(good), "removed": len(opts) - len(good),
            "cheapest": min((o["price"] for o in good), default=None),
            "places": sum(1 for p in state["probes"] if p["search"] == s["id"]) if s["tool"] != "search_flights" else None,
        })
    return rows


def cmd_init(a, st_path: Path) -> None:
    trip = json.loads(Path(a.trip).read_text(encoding="utf-8"))
    try:
        S.check_trip_input(trip)
    except ValueError as e:
        sys.exit(str(e))
    state = S.new_state(trip)
    cfg = D.config_for(state)
    try:
        state["limits"] = D.d1_limits(cfg, trip)
    except ValueError as e:
        sys.exit(str(e))
    credits = a.credits
    if a.allowance:
        credits = json.loads(Path(a.allowance).read_text(encoding="utf-8"))["credits"]["now"]
    if credits is None:
        sys.exit("give --allowance FILE or --credits N")
    state["budget"] = D.budget(cfg, credits)
    state["log"].append("init")
    S.save(state, st_path)
    out({"limits": state["limits"], "budget": state["budget"]})


def cmd_plan(a, st_path: Path) -> None:
    state = S.load(st_path)
    cfg = D.config_for(state)
    airports = D.airports_for(state)
    trip = state["trip"]
    codes = [trip["home"], *trip.get("nearby_hubs", [])] + [c for r in trip["regions"] for c in (r["entry"], r["exit"])]
    missing = airports.missing(codes)
    if missing:
        sys.exit(f"unknown airports {missing}: add them with airport-add CODE LAT LON")
    if state["segments"]:
        sys.exit("plan already ran for this state; start a new state file to plan again")
    state["segments"], problems = D.d2_segments(cfg, trip, airports)
    state["heuristics"] = D.d3_heuristics(cfg, state, airports)
    D.d4_wave1(cfg, state)
    over = D.spent(state, "1") - state["budget"]["units"]["wave1"]
    state["log"].append("plan")
    S.save(state, st_path)
    out({"segments": state["segments"], "problems": problems, "heuristics": state["heuristics"],
         "wave1_cost": D.spent(state, "1"), "wave1_units": state["budget"]["units"]["wave1"],
         "over_budget": max(0, over), "calls": calls(state, "1")})


def cmd_calls(a, st_path: Path) -> None:
    out(calls(S.load(st_path), a.wave))


def cmd_summary(a, st_path: Path) -> None:
    state = S.load(st_path)
    rows = wave_summary(state, a.wave)
    pending = [c["search"] for c in calls(state) if c["wave"] in (a.wave, "R")]
    out({"wave": a.wave, "searches": rows, "still_planned": pending, "gaps": state["gaps"]})


def cmd_ingest(a, st_path: Path) -> None:
    state = S.load(st_path)
    cfg = D.config_for(state)
    search = next((s for s in state["searches"] if s["id"] == a.search), None)
    if search is None:
        sys.exit(f"no search {a.search}")
    if a.probe:
        res = D.ingest_probe(cfg, state, search, P.parse_probe(Path(a.probe).read_text(encoding="utf-8")))
    else:
        if not a.results:
            sys.exit("give --results FILE (and --start FILE for a date window)")
        start = None
        if a.start:
            start = P.parse_search_start(Path(a.start).read_text(encoding="utf-8"), search["args"]["date_from"])
        parsed = P.parse_results(Path(a.results).read_text(encoding="utf-8"))
        res = D.ingest_results(cfg, state, search, parsed, start)
    state["log"].append(f"ingest {a.search}")
    S.save(state, st_path)
    out(res)


def cmd_gateways(a, st_path: Path) -> None:
    state = S.load(st_path)
    cfg = D.config_for(state)
    wave2_done = any(s["wave"] == "2" and s["status"] in ("done", "empty") and s.get("gateway")
                     for s in state["searches"])
    if wave2_done:
        new = D.d14_carrier_hubs(cfg, state)
        state["log"].append("gateways (D14)")
        S.save(state, st_path)
        out({"d14_added": [s["id"] for s in new], "calls": calls(state, "2")})
        return
    try:
        res = D.plan_wave2(cfg, state)
    except UnknownAirport as e:
        sys.exit(f"unknown airport {e}: add it with airport-add CODE LAT LON")
    state["gateway"] = {"d6": res["d6"], "d5": res["d5"]}
    state["log"].append("gateways")
    S.save(state, st_path)
    out({"d6": res["d6"], "d5": res["d5"], "cut": res["cut"],
         "wave2_cost": D.spent(state, "2"), "wave2_units": state["budget"]["units"]["wave2"],
         "calls": calls(state, "2")})


def cmd_build(a, st_path: Path) -> None:
    state = S.load(st_path)
    cfg = D.config_for(state)
    pending = [s["id"] for s in state["searches"] if s["status"] == "planned"]
    res = B.build_plans(cfg, state)
    state["plans"] = res["plans"]
    state["finalists"] = res["finalists"]
    state["log"].append("build")
    S.save(state, st_path)
    if res["empty_slots"]:
        out({"error": "no route agrees with the hard limits", "empty_slots": res["empty_slots"],
             "removed_routes": res["removed_routes"][:30], "pending_searches": pending})
        return
    head = f"{len(res['plans'])} plans; finalists: {', '.join(str(p['rank']) for p in res['finalists'])}"
    if pending:
        head += f"\n\nNot yet ingested: {', '.join(pending)}"
    out(head + "\n\n" + R.plans_table(state, res["plans"][:max(8, len(res["finalists"]))]))


def cmd_confirm(a, st_path: Path) -> None:
    state = S.load(st_path)
    cfg = D.config_for(state)
    state["finalists"] = B.ensure_min_finalists(cfg, state)
    new = D.wave3_searches(cfg, state)
    D.d7_cut(state, "3")
    state["log"].append("confirm")
    S.save(state, st_path)
    out({"finalists": [p["rank"] for p in state["finalists"]],
         "wave3_calls": calls(state, "3"),
         "note": "" if new else "No finalist price is an estimate. Bag fee estimates (D10) are confirmed at booking."})


def cmd_next(a, st_path: Path) -> None:
    state = S.load(st_path)
    cfg = D.config_for(state)
    today = date.fromisoformat(a.today) if a.today else date.today()
    out(B.d15_next_step(cfg, state, today))


def cmd_report(a, st_path: Path) -> None:
    state = S.load(st_path)
    if not state["finalists"]:
        sys.exit("no finalists; run build")
    out("## Finalists\n\n" + R.plans_table(state, state["finalists"]) + "\n\n## Notes\n\n" + R.notes(state))


def cmd_airport_add(a, st_path: Path) -> None:
    state = S.load(st_path)
    extra = state["trip"].setdefault("extra_airports", {})
    extra[a.code] = {"lat": a.lat, "lon": a.lon, "city_code": a.city or a.code, "name": a.name or a.code,
                     "country": ""}
    S.save(state, st_path)
    out({"added": a.code})


def cmd_rules(a, st_path: Path | None) -> None:
    from plib.registry import RULES
    order = sorted(RULES, key=lambda r: int(r[1:]))
    out({r: RULES[r] for r in order})


def cmd_status(a, st_path: Path) -> None:
    state = S.load(st_path)
    by = {}
    for s in state["searches"]:
        by.setdefault(s["wave"], {}).setdefault(s["status"], 0)
        by[s["wave"]][s["status"]] += 1
    out({"budget": state["budget"], "spent": {w: D.spent(state, w) for w in ("1", "2", "3", "R")},
         "searches": by, "options": len(state["options"]), "plans": len(state["plans"]),
         "finalists": [p["rank"] for p in state["finalists"]], "gaps": state["gaps"], "log": state["log"]})


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--state", help="path of the trip state file (JSON); every command but 'rules' needs it")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init")
    p.add_argument("--trip", required=True)
    p.add_argument("--allowance")
    p.add_argument("--credits", type=float)
    sub.add_parser("plan")
    p = sub.add_parser("calls")
    p.add_argument("--wave")
    p = sub.add_parser("summary")
    p.add_argument("--wave", required=True)
    p = sub.add_parser("ingest")
    p.add_argument("search")
    p.add_argument("--start")
    p.add_argument("--results")
    p.add_argument("--probe")
    sub.add_parser("gateways")
    sub.add_parser("build")
    sub.add_parser("confirm")
    p = sub.add_parser("next")
    p.add_argument("--today")
    sub.add_parser("report")
    p = sub.add_parser("airport-add")
    p.add_argument("code")
    p.add_argument("lat", type=float)
    p.add_argument("lon", type=float)
    p.add_argument("--city")
    p.add_argument("--name")
    sub.add_parser("status")
    sub.add_parser("rules")
    a = ap.parse_args(argv)
    if a.cmd != "rules" and not a.state:
        ap.error("--state is required")
    handler = globals()["cmd_" + a.cmd.replace("-", "_")]
    handler(a, Path(a.state) if a.state else None)


if __name__ == "__main__":
    main()
