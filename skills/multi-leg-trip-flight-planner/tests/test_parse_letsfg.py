"""The parser against real LetsFG output captured on 2026-12-21."""

from plib import parse_letsfg as P


def read(fix, name):
    return (fix / "letsfg" / name).read_text(encoding="utf-8")


def test_results_single_ticket(fix):
    r = P.parse_results(read(fix, "results_CLT_AMM_2027-07-21.txt"))
    assert r["status"] == "ok"
    assert r["found"] == 172
    assert r["search_id"] == "ws_03ad7b796e5d46b8"
    assert r["usual_price"] == 1072
    assert [o["rank"] for o in r["offers"]] == [1, 2, 3, 4, 5, 9]
    first = r["offers"][0]
    assert first["price"] == 729 and first["currency"] == "USD"
    assert (first["origin"], first["destination"]) == ("CLT", "AMM")
    assert first["depart"] == "2027-07-21T18:59" and first["arrive"] == "2027-07-23T14:25"
    assert first["duration_min"] == 36 * 60 + 26
    assert first["stops"] == ["JFK", "RUH"] and first["layovers_min"] == [14 * 60 + 49, 4 * 60 + 50]
    assert first["bags_checked_included"] is True
    assert first["offer_id"] == "wo_266abd134adb"
    assert first["separate_tickets"] is False
    fastest = r["offers"][-1]
    assert fastest["stops"] == ["ORD"] and fastest["price"] == 1063


def test_results_self_transfer_and_unknown_bags(fix):
    r = P.parse_results(read(fix, "results_OTP_AMM_2027-07-22.txt"))
    split = r["offers"][0]
    assert split["separate_tickets"] is True
    assert split["refundable"] is False
    assert split["bags_checked_included"] is False  # Only a cabin bag is included.
    assert split["self_transfers"] == [{
        "arrive_airport": "IST", "depart_airport": "IST",
        "arrive": "2027-07-22T14:20", "depart": "2027-07-22T18:35", "gap_min": 255,
    }]
    no_bag_line = r["offers"][1]
    assert no_bag_line["bags_checked_included"] is None
    assert no_bag_line["fare"] == "BASIC"


def test_results_empty(fix):
    r = P.parse_results(read(fix, "results_empty_BUH_AMM.txt"))
    assert r["status"] == "empty" and r["offers"] == []
    assert r["search_id"] == "ws_7671548584de4790"


def test_unreadable_text():
    assert P.parse_results("something else entirely")["status"] == "unknown"


def test_search_start_calendar(fix):
    s = P.parse_search_start(read(fix, "search_start_window_CLT_AMM.txt"), "2027-07-20")
    assert s["search_id"] == "ws_03ad7b796e5d46b8"
    assert s["calendar"] == {"2027-07-20": 605, "2027-07-21": 575, "2027-07-22": 646, "2027-07-23": 675}
    assert s["calendar_currency"] == "EUR"
    assert s["day_chosen"] == "2027-07-21"


def test_calendar_across_year_end():
    text = 'CALENDAR (x): Fri 31 Dec ~100, Sat 1 Jan ~90.\n{"search_id": "ws_x"}'
    s = P.parse_search_start(text, "2027-12-31")
    assert s["calendar"] == {"2027-12-31": 100, "2028-01-01": 90}


def test_probe_explore(fix):
    p = P.parse_probe(read(fix, "explore_AMM_Europe_2027-07-22.json"))
    assert p["source"] == "explore_destinations" and p["origin"] == "AMM"
    assert [x["iata"] for x in p["places"][:2]] == ["IST", "ATH"]
    assert p["places"][1]["distance_km"] == 1297


def test_probe_find_deals_empty(fix):
    p = P.parse_probe(read(fix, "find_deals_AMM_2027-07.json"))
    assert p["source"] == "find_deals" and p["places"] == []


def test_summary_mode_infers_self_transfer(fix):
    """Summary mode (the default in config) has no leg lines; the parser still reads every offer."""
    full = P.parse_results(read(fix, "results_OTP_AMM_2027-07-22.txt"))
    summ = P.parse_results(read(fix, "results_OTP_AMM_2027-07-22_summary.txt"))
    assert summ["status"] == "ok" and summ["found"] == 125
    assert [o["price"] for o in summ["offers"]] == [174, 209, 211, 248]
    for key in ("depart", "arrive", "duration_min", "stops", "bags_checked_included", "offer_id"):
        assert summ["offers"][0][key] == full["offers"][0][key]
    split = summ["offers"][0]
    assert split["legs"] == []
    # The longest layover (OTP, 4h55m) is taken as the change of ticket; in full mode it is IST, 4h15m.
    assert split["self_transfers"] == [{"arrive_airport": "OTP", "depart_airport": "OTP", "arrive": None,
                                        "depart": None, "gap_min": 295, "inferred": True}]


def test_party_of_two_prices_are_per_person(fix):
    """Captured by the wave subagent on 2026-12-21: 2 adults change the offer header."""
    r = P.parse_results(read(fix, "results_CAI_OTP_2027-08-09_2adults_summary.txt"))
    assert r["status"] == "ok" and r["found"] == 170
    assert [o["price"] for o in r["offers"]] == [192, 196, 219, 244, 266]
    assert r["offers"][0]["party_total"] == 384
    assert r["offers"][0]["airline"] == "Sky Express"
    assert r["offers"][2]["stops"] == [] and r["offers"][2]["duration_min"] == 170
