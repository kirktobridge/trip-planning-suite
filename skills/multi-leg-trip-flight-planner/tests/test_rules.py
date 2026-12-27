"""Unit tests for the decision rules. Values come from config.yaml unless a test overrides them."""

import copy
from datetime import date

import pytest

from plib import build as B
from plib import rules as D
from plib import state as S
from plib.config import Config
from plib.geo import Airports


@pytest.fixture
def cfg():
    return Config.load()


def planned_state(cfg, trip, credits=60):
    st = S.new_state(trip)
    st["limits"] = D.d1_limits(cfg, trip)
    st["budget"] = D.budget(cfg, credits)
    st["segments"], _ = D.d2_segments(cfg, trip, Airports())
    return st


def opt(**kw):
    base = {"id": "X.1", "price": 100.0, "currency": "USD", "origin": "AAA", "destination": "BBB",
            "depart": "2027-07-22T10:00", "arrive": "2027-07-22T12:00", "duration_min": 120,
            "stops": [], "layovers_min": [], "flights": ["XX1"], "bags_checked_included": True,
            "separate_tickets": False, "self_transfers": [], "legs": [], "estimate": False,
            "removed": [], "airline": "X"}
    base.update(kw)
    return base


def test_config_override_and_unknown_key():
    cfg = Config.load({"defaults.time_value_per_traveler_per_hour": 40})
    assert cfg("defaults.time_value_per_traveler_per_hour") == 40
    with pytest.raises(KeyError):
        Config.load({"defaults.no_such_key": 1})


def test_budget_shares_add_up(cfg):
    b = D.budget(cfg, 60)
    assert b["units"] == {"wave1": 15, "wave2": 21, "wave3": 15, "reserve": 9}
    assert sum(b["units"].values()) == 60


def test_d1_records_defaults_used(cfg, trip_input):
    lim = D.d1_limits(cfg, trip_input)
    assert lim["separate_tickets_acceptable"] is True
    assert "separate_tickets_acceptable" not in lim["defaults_used"]
    assert "checked_bags_per_traveler" not in lim["defaults_used"]
    assert "time_value_per_traveler_per_hour" in lim["defaults_used"]


def test_d2_dates(cfg, trip_input):
    segs, problems = D.d2_segments(cfg, trip_input, Airports())
    assert problems == []
    by = {s["id"]: s for s in segs}
    assert by["out"]["arrive_by"] == "2027-07-23"          # event 24th − 1 buffer day
    assert (by["out"]["date_from"], by["out"]["date_to"]) == ("2027-07-21", "2027-07-22")
    assert by["int1"]["date_from"] == "2027-07-28"         # 23rd + 5 days in Jordan
    assert by["ret"]["date_from"] == "2027-08-08"          # 28th + 11 days in Egypt


def test_d2_reports_event_conflict(cfg, trip_input):
    trip = copy.deepcopy(trip_input)
    trip["fixed_events"].append({"name": "Nile cruise", "date": "2027-07-27", "region": 1})
    _, problems = D.d2_segments(cfg, trip, Airports())
    assert problems and "Nile cruise" in problems[0]


def test_d2_buffer_after_event(cfg, trip_input):
    def problems(date_, **values):
        trip = copy.deepcopy(trip_input)
        trip["fixed_events"].append({"name": "Dinner", "date": date_, "region": 0})
        trip["user_values"].update(values)
        return D.d2_segments(cfg, trip, Airports())[1]

    # The party is in region 0 from 2027-07-23 to 2027-07-28.
    assert problems("2027-07-28") == []
    assert "Dinner" in problems("2027-07-29")[0]
    after = {"defaults.buffer_after_event_days": 2}
    assert problems("2027-07-26", **after) == []
    assert "2027-07-29" in problems("2027-07-27", **after)[0]


def test_d1_stopover_nights_min_and_max(cfg, trip_input):
    def nights(**values):
        given = {f"defaults.stopover_nights_{k}": v for k, v in values.items()}
        lim = D.d1_limits(Config.load(given), {**trip_input, "user_values": given})
        return lim["stopover_nights_min"], lim["stopover_nights_max"]

    assert nights(min=4) == (4, 4)
    assert nights(max=0) == (0, 0)
    with pytest.raises(ValueError):
        nights(min=3, max=2)


@pytest.mark.parametrize("day, min_nights, removed", [
    ("22", 2, False),   # Same day: a connection, not a stopover
    ("23", 2, True),
    ("24", 2, False),
    ("23", 1, False),
])
def test_stopover_nights_min(cfg, trip_input, day, min_nights, removed):
    st = planned_state(cfg, trip_input)
    st["limits"]["stopover_nights_min"] = min_nights
    for i, purpose in enumerate(("gw_out_1", "gw_out_2")):
        st["searches"].append({"id": f"S{i}", "purpose": purpose, "segment": "out", "gateway": "IST",
                               "status": "done", "wave": "2", "cost": 1})
    st["options"] = [
        opt(id="S0.1", search="S0", purpose="gw_out_1", segment="out", gateway="IST",
            origin="CLT", destination="IST", depart="2027-07-22T00:30", arrive="2027-07-22T08:00"),
        opt(id="S1.1", search="S1", purpose="gw_out_2", segment="out", gateway="IST",
            origin="IST", destination="AMM", depart=f"2027-07-{day}T18:00", arrive=f"2027-07-{day}T20:00"),
    ]
    [route] = B.build_routes(cfg, st)["out"]
    assert any("stopover_nights_min" in x for x in route["remove"]) == removed


def test_d2_same_city_needs_no_internal_segment(cfg, trip_input):
    trip = copy.deepcopy(trip_input)
    trip["regions"][1]["entry"] = "AMM"
    segs, _ = D.d2_segments(cfg, trip, Airports())
    assert [s["id"] for s in segs] == ["out", "ret"]


def test_d6_charlotte_amman_triggers_scan(cfg, trip_input):
    st = planned_state(cfg, trip_input)
    st["options"] = [opt(id="S1.1", purpose="baseline_out", segment="out", price=729.0),
                     opt(id="S3.1", purpose="baseline_ret", segment="ret", price=600.0)]
    res = D.d6_gateway_scan(cfg, st, Airports())
    assert res["out"]["scan"] is True          # 729 > 0.07 × ~10,080 km
    assert res["ret"]["scan"] is False         # 600 < 0.07 × ~9,880 km


def test_d6_chicago_example_does_not_scan(cfg):
    # heuristics.md P3: Chicago → Amman at $599 is about $0.06 per km.
    km = Airports().distance_km("ORD", "AMM")
    assert 599 < cfg("gateways.scan_price_per_km") * km


def test_d6_no_separate_tickets(cfg, trip_input):
    trip = copy.deepcopy(trip_input)
    trip["user_values"] = {"defaults.separate_tickets_acceptable": False}
    st = planned_state(Config.load(trip["user_values"]), trip)
    assert D.d6_gateway_scan(Config.load(trip["user_values"]), st, Airports())["out"]["scan"] is False


def test_d5_order_and_distance_filter(cfg, trip_input):
    trip = copy.deepcopy(trip_input)
    trip["preferred_gateways"] = ["ATH"]
    st = planned_state(cfg, trip)
    st["options"] = [opt(id="S1.1", purpose="baseline_out", segment="out", stops=["JFK", "IST"]),
                     opt(id="S1.2", purpose="baseline_out", segment="out", stops=["FRA"]),
                     opt(id="S1.3", purpose="baseline_out", segment="out", stops=["IST"])]
    st["probes"] = [{"iata": "OTP", "price": 101, "segment": "out", "distance_km": 1750},
                    {"iata": "IST", "price": 200, "segment": "out", "distance_km": 1244}]
    res = D.d5_candidates(cfg, st, Airports(), "out")
    order = [c["iata"] for c in res["candidates"]]
    assert order == ["ATH", "IST", "OTP", "FRA"]       # preferred, probe+baseline, probe, baseline
    assert {"iata": "JFK", "why": "distance ratio 0.91 > max_distance_ratio"} in res["dropped"]


def test_d5_unknown_airport_uses_probe_distance(cfg, trip_input):
    st = planned_state(cfg, trip_input)
    st["probes"] = [{"iata": "ZZZ", "price": 50, "segment": "out", "distance_km": 900}]
    res = D.d5_candidates(cfg, st, Airports(), "out")
    assert res["candidates"][0]["iata"] == "ZZZ" and res["missing_airports"] == []


def test_d7_cuts_gateways_from_the_end(cfg, trip_input):
    st = planned_state(cfg, trip_input, credits=8)          # wave2 = 2 units
    for g in ("IST", "ATH"):
        D.gateway_searches(cfg, st, "out", g)
    cut = D.d7_cut(st, "2")
    kept = {s["gateway"] for s in st["searches"] if s["status"] == "planned"}
    assert kept == {"IST"} and len(cut) == 2


def test_d13_city_code_then_date_shift(cfg, trip_input):
    st = planned_state(cfg, trip_input)
    s = D.search_record(st, cfg, wave="2", purpose="gw_out_2", segment="out", tool="search_flights",
                        rule="D5", args={"origin": "BUH", "destination": "AMM", "date_from": "2027-07-21"})
    msg = D.d13_retry(cfg, st, s, Airports())
    retry = st["searches"][-1]
    assert "BUH → OTP" in msg and retry["args"]["origin"] == "OTP" and retry["wave"] == "R"
    # The retry also fails: max_retries is 1, so the route becomes a gap.
    assert D.d13_retry(cfg, st, retry, Airports()) is None
    assert st["gaps"][-1]["route"] == "OTP→AMM"


def test_d13_date_shift_for_airport_code(cfg, trip_input):
    st = planned_state(cfg, trip_input)
    s = D.search_record(st, cfg, wave="1", purpose="internal", segment="int1", tool="search_flights",
                        rule="D4", args={"origin": "AMM", "destination": "CAI", "date_from": "2027-07-28"})
    D.d13_retry(cfg, st, s, Airports())
    assert st["searches"][-1]["args"]["date_from"] == "2027-07-29"


def test_d8_option_flags(cfg):
    night = opt(arrive="2027-07-23T03:25")
    assert B.option_flags(cfg, night)["night_arrivals"] == 1
    short = opt(self_transfers=[{"arrive_airport": "IST", "depart_airport": "IST", "arrive": "2027-07-22T14:20",
                                 "depart": "2027-07-22T18:35", "gap_min": 255}])
    f = B.option_flags(cfg, short)
    assert f["short_buffers"] == 1 and not f["remove"]
    too_short = opt(self_transfers=[{"arrive_airport": "IST", "depart_airport": "IST", "arrive": "2027-07-22T14:20",
                                     "depart": "2027-07-22T16:00", "gap_min": 100}])
    assert B.option_flags(cfg, too_short)["remove"]
    change = opt(self_transfers=[{"arrive_airport": "IST", "depart_airport": "SAW", "arrive": "2027-07-22T10:00",
                                  "depart": "2027-07-22T14:00", "gap_min": 240}])
    assert B.option_flags(cfg, change)["remove"]           # < 5 h with an airport change
    midnight = opt(depart="2027-08-08T00:40")
    assert any("night of 2027-08-07" in x for x in B.option_flags(cfg, midnight)["flags"])
    long_lay = opt(stops=["JFK"], layovers_min=[14 * 60])
    assert any("long layover" in x for x in B.option_flags(cfg, long_lay)["flags"])


def test_d9_same_city(cfg):
    a = Airports()
    assert D.same_city(cfg, a, "IST", "SAW")
    assert D.same_city(cfg, a, "JFK", "LGA")
    assert not D.same_city(cfg, a, "IST", "ESB")


def test_d10_bag_fee(cfg, trip_input):
    st = planned_state(cfg, trip_input)
    assert B.bag_fee(cfg, st, opt(bags_checked_included=True)) == (0.0, False)
    assert B.bag_fee(cfg, st, opt(bags_checked_included=None)) == (60.0, True)
    assert B.bag_fee(cfg, st, opt(bags_checked_included=False)) == (60.0, True)


def test_d11_partial_cost(cfg, trip_input):
    st = planned_state(cfg, trip_input)
    r = B._new_route("out", "single", [opt()])
    r.update(price=500, bag_fees=60, hotel=80, transfer=50, travel_min=600, transfer_hours=2,
             short_buffers=1, night_arrivals=1, estimate_amount=60)
    expected = 500 + 60 + 80 + 50 + 25 * 12 + 75 + 40 + 0.15 * 60
    assert B.partial_cost(cfg, st, r) == pytest.approx(expected)


def test_d12_tie_band_prefers_fewer_separate_tickets(cfg):
    plans = [
        {"adjusted_cost": 1000, "separate_tickets": 2, "travel_hours": 20, "price": 900, "name": "a"},
        {"adjusted_cost": 1020, "separate_tickets": 0, "travel_hours": 30, "price": 950, "name": "b"},
        {"adjusted_cost": 1200, "separate_tickets": 0, "travel_hours": 10, "price": 800, "name": "c"},
    ]
    assert [p["name"] for p in B.d12_order(cfg, plans)] == ["b", "a", "c"]


def test_d12_extra_finalist(cfg):
    ranked = [{"adjusted_cost": c} for c in (1000, 1010, 1020, 1090, 1200)]
    assert len(B.d12_finalists(cfg, ranked)) == 4
    ranked[3]["adjusted_cost"] = 1150
    assert len(B.d12_finalists(cfg, ranked)) == 3


def test_leave_days():
    assert B.leave_days(date(2027, 7, 19), date(2027, 7, 25)) == 5   # Mon to Sun


def test_d15_rows(cfg):
    st = {"finalists": [], "options": []}
    assert "No plan" in B.d15_next_step(cfg, st, date(2027, 1, 1))
    route = {"depart": "2027-07-21T13:15"}
    st = {"options": [opt(id="A")], "finalists": [
        {"options": ["A"], "adjusted_cost": 1000, "routes": [route]},
        {"options": ["A"], "adjusted_cost": 1200, "routes": [route]}]}
    assert "Watch the price" in B.d15_next_step(cfg, st, date(2027, 1, 1))
    assert "book" in B.d15_next_step(cfg, st, date(2027, 7, 1))
    st["finalists"][1]["adjusted_cost"] = 1010
    assert "more dates" in B.d15_next_step(cfg, st, date(2027, 7, 1))
    st["options"][0]["estimate"] = True
    assert "Confirm the price" in B.d15_next_step(cfg, st, date(2027, 7, 1))


def test_d8_inferred_self_transfer_has_no_times(cfg):
    st = opt(self_transfers=[{"arrive_airport": "IST", "depart_airport": "IST", "arrive": None, "depart": None,
                              "gap_min": 255, "inferred": True}])
    f = B.option_flags(cfg, st)
    assert f["short_buffers"] == 1 and not f["remove"]


def test_calls_use_config_result_settings(cfg, trip_input, tmp_path, capsys):
    import json
    import planner
    p = tmp_path / "in.json"
    p.write_text(json.dumps(trip_input))
    s = tmp_path / "t.json"
    planner.main(["--state", str(s), "init", "--trip", str(p), "--credits", "60"])
    planner.main(["--state", str(s), "plan"])
    capsys.readouterr()
    planner.main(["--state", str(s), "calls", "--wave", "1"])
    first = json.loads(capsys.readouterr().out)[0]
    assert first["args"]["response_mode"] == cfg("search.response_mode")
    assert first["results_args"] == {"wait_for_all": True, "response_mode": cfg("search.response_mode"),
                                     "max_results": cfg("search.max_results")}
