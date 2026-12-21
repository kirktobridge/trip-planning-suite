"""Markdown output for the model to show or adapt."""

from __future__ import annotations

from .rules import option_by_id


def money(x: float, cur: str) -> str:
    return f"{x:,.0f} {cur}"


def plans_table(state: dict, plans: list[dict]) -> str:
    cur = state["trip"].get("currency", "USD")
    regions = state["trip"]["regions"]
    days = ", ".join(f"{r['name']} {r['days']}" for r in regions)
    lines = [
        "| # | Plan | Total per traveler | Total party | Adjusted cost | Flights | Travel hours | Stopover hours | Days per region | Leave days | Risks |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for p in plans:
        flights = []
        for oid in p["options"]:
            o = option_by_id(state, oid)
            flights.append(f"{o['origin']}→{o['destination']} {o['depart'][5:16].replace('T', ' ')} "
                           f"{', '.join(o['flights']) or o['airline']} ({money(o['price'], o['currency'])})")
        risks = "; ".join(dict.fromkeys(p["flags"])) or "none"
        lines.append(
            f"| {p['rank']} | {p['name']} | {money(p['total_per_traveler'], cur)} | {money(p['total_party'], cur)} | "
            f"{money(p['adjusted_cost'], cur)} | {'<br>'.join(flights)} | {p['travel_hours']:.1f} | "
            f"{p['stopover_hours']:.1f} | {days} | {p['leave_days']} | {risks} |")
    return "\n".join(lines)


def notes(state: dict) -> str:
    out = []
    used = state["limits"].get("defaults_used", [])
    if used:
        out.append("**Defaults used (D1):** " + ", ".join(f"{k} = {state['limits'][k]}" for k in used))
    if state["gaps"]:
        out.append("**Searches with no results (R3):** " + "; ".join(
            f"{g['route']} {g.get('date') or ''} {g.get('note', '')}".strip() for g in state["gaps"]))
    if state["service_facts"]:
        out.append("**Service facts:** " + "; ".join(f"[{f['rule']}] {f['text']}" for f in state["service_facts"]))
    cals = [s for s in state["searches"] if s.get("calendar")]
    if cals:
        out.append("**Calendar prices are estimates:** " + "; ".join(
            f"{s['args']['origin']}→{s['args']['destination']} " + ", ".join(
                f"{k[5:]} ~{v:.0f} {s['calendar_currency']}" for k, v in sorted(s["calendar"].items()))
            for s in cals))
    if state.get("heuristics"):
        out.append("**Heuristics that apply (D3):** " + ", ".join(h["id"] for h in state["heuristics"]))
    return "\n\n".join(out)
