"""The full command sequence on the Charlotte → Jordan → Egypt → Charlotte example.

Real LetsFG fixtures where they exist; synthetic ones (tests/fixtures/synthetic) for the rest.
"""

import json

from plib import state as S
import planner


def run(capsys, state_path, *args):
    planner.main(["--state", str(state_path), *args])
    return capsys.readouterr().out


def test_full_flow(tmp_path, capsys, fix, trip_input):
    trip_input["preferred_gateways"] = ["OTP"]
    trip_file = tmp_path / "in.json"
    trip_file.write_text(json.dumps(trip_input))
    st = tmp_path / "trip.json"
    L, Y = fix / "letsfg", fix / "synthetic"

    run(capsys, st, "init", "--trip", str(trip_file), "--allowance", str(L / "allowance.json"))
    assert S.load(st)["budget"]["total"] == 31

    plan = json.loads(run(capsys, st, "plan"))
    assert [c["purpose"] for c in plan["calls"]] == ["baseline_out", "internal", "baseline_ret", "probe", "probe"]
    assert plan["calls"][0]["args"]["date_to"] == "2027-07-22"

    run(capsys, st, "ingest", "S1", "--start", str(L / "search_start_window_CLT_AMM.txt"),
        "--results", str(L / "results_CLT_AMM_2027-07-21.txt"))
    run(capsys, st, "ingest", "S2", "--results", str(Y / "results_AMM_CAI_2027-07-28.txt"))
    run(capsys, st, "ingest", "S3", "--results", str(L / "results_CAI_CLT_2027-08-08.txt"))
    run(capsys, st, "ingest", "S4", "--probe", str(L / "explore_AMM_Europe_2027-07-22.json"))
    run(capsys, st, "ingest", "S5", "--probe", str(L / "explore_AMM_Europe_2027-07-22.json"))

    gw = json.loads(run(capsys, st, "gateways"))
    assert gw["d6"]["out"]["scan"] is True
    assert gw["d5"]["out"]["candidates"][0]["iata"] == "OTP"
    first_calls = [(c["purpose"], c["args"]["origin"], c["args"]["destination"]) for c in gw["calls"][:2]]
    assert first_calls == [("gw_out_1", "CLT", "OTP"), ("gw_out_2", "OTP", "AMM")]
    assert gw["wave2_cost"] <= gw["wave2_units"]

    run(capsys, st, "ingest", "S6", "--results", str(Y / "results_CLT_OTP_2027-07-19.txt"))
    run(capsys, st, "ingest", "S7", "--results", str(L / "results_OTP_AMM_2027-07-22.txt"))
    empty = json.loads(run(capsys, st, "ingest", "S8", "--results", str(L / "results_empty_BUH_AMM.txt")))
    assert empty["retry"].endswith("date +1 day")

    table = run(capsys, st, "build")
    assert "via OTP (2 nights)" in table
    state = S.load(st)
    assert len(state["finalists"]) >= 3
    best = state["plans"][0]
    assert best["adjusted_cost"] <= state["plans"][-1]["adjusted_cost"]
    gw_plan = next(p for p in state["plans"] if "via OTP" in p["name"])
    assert gw_plan["stopover_hours"] > 0 and gw_plan["separate_tickets"] >= 1

    summary = json.loads(run(capsys, st, "summary", "--wave", "2"))
    rows = {r["search"]: r for r in summary["searches"]}
    assert rows["S7"]["options"] == 5 and rows["S7"]["cheapest"] == 174
    retry_id = empty["retry"].split(":")[0]
    assert rows["S8"]["status"] == "empty" and rows[retry_id]["status"] == "planned"
    assert retry_id in summary["still_planned"]

    conf = json.loads(run(capsys, st, "confirm"))
    assert conf["wave3_calls"] == []
    assert "more dates" in run(capsys, st, "next", "--today", "2026-12-21")
    report = run(capsys, st, "report")
    assert "## Finalists" in report and "[C2]" in report
