# test_scoring.py - code checks for airport/scoring.py against docs/spec.md. No network, no model.
# A tiny snapshot is built in memory below; every expected number is worked out by hand in the
# comments, so a failing test points at a formula, not at the data. One smoke test at the end reads
# the committed data/ snapshot and checks the values quoted in the spec.
# Run: .venv\Scripts\python -m pytest tests -v

import math

import numpy as np
import pandas as pd
import pytest

from airport import data, scoring
from airport.data import Snapshot

# ---- The hand-made snapshot ----------------------------------------------------------------------
#
# Traffic (one month per year, so the year = that month):
#   code  2019 pax / seats    2025 pax / seats    P1 growth  P2 LF   P3 seat lag = LF25/LF19 - 1
#   AAA   100,000 / 125,000   200,000 / 250,000   +100%      0.80    0.80/0.80 - 1 =  0
#   BBB   200,000 / 250,000   300,000 / 400,000   +50%       0.75    0.75/0.80 - 1 = -0.0625
#   CCC   100,000 / 200,000   150,000 / 200,000   +50%       0.75    0.75/0.50 - 1 = +0.5
#   DDD   100,000 / 100,000   100,000 / 125,000   0%         0.80    0.80/1.00 - 1 = -0.2   (exactly the floor: in)
#   EEE    50,000 /  60,000    99,999 / 120,000   below the floor: out of scope
#   LAX, PWM, PDX: known airports with no traffic at all (decision 17: out of scope, 0 passengers)
#
# Percentiles (n = 4, lowest = 1, ties share the average rank, pct = 100 * rank / 4):
#   P1: DDD 0 -> 1, BBB/CCC 0.5 -> 2.5, AAA 1.0 -> 4      => AAA 100, BBB 62.5, CCC 62.5, DDD 25
#   P2: BBB/CCC 0.75 -> 1.5, AAA/DDD 0.80 -> 3.5          => AAA 87.5, BBB 37.5, CCC 37.5, DDD 87.5
#   P3: DDD -0.2 -> 1, BBB -0.0625 -> 2, AAA 0 -> 3, CCC 0.5 -> 4 => AAA 75, BBB 50, CCC 100, DDD 25
#
# Fares: markets at 100 mi and 400 mi only. At each distance the high fares and the low fares have
# the same total weight, so the weighted line goes exactly through 100 mi -> $100 and 400 mi -> $200:
#   ln(fare) = ln(10) + 0.5 ln(miles)   (a = 2.302585, b = 0.5)
# Every fare is either 2x the line (premium +1.0) or half of it (premium -0.5).
#   AAA (5 markets): +1.0 w30, +1.0 w10, -0.5 w10, -0.5 w10, -0.5 w20 (the AAA-BBB market)
#        P4 = (30 + 10 - 5 - 5 - 10) / 80 = 0.25
#   BBB (5 markets): -0.5 w20 (AAA-BBB), +1.0 w20, -0.5 w20, +1.0 w5, -0.5 w5
#        P4 = (-10 + 20 - 10 + 5 - 2.5) / 70 = 2.5 / 70 = 0.0357
#   CCC (4 markets): too few -> P4 missing. DDD: only a 0-mile market (ignored) -> 0 markets.
#   P4 percentiles (n = 2): AAA 100, BBB 50.
#
# Scores (average of the available percentiles):
#   AAA (100 + 87.5 + 75 + 100) / 4 = 90.625 -> 90.6, 4 of 4, rank 1
#   CCC (62.5 + 37.5 + 100) / 3     = 66.67  -> 66.7, 3 of 4, rank 2
#   BBB (62.5 + 37.5 + 50 + 50) / 4 = 50.0,           4 of 4, rank 3
#   DDD (25 + 87.5 + 25) / 3        = 45.83  -> 45.8, 3 of 4, rank 4


def traffic_row(code, month, pax, seats, dep=100, dom_dep=None):
    """One r495 month. Domestic = total unless dom_dep says otherwise (only departures differ)."""
    dom_dep = dep if dom_dep is None else dom_dep
    return {"code": code, "year": int(month[:4]), "month": month,
            "total_departures": dep, "total_passengers": pax, "total_seats": seats,
            "total_freight_lbs": 0, "total_mail_lbs": 0, "total_distance_flight": 500.0,
            "domestic_departures": dom_dep, "domestic_passengers": pax, "domestic_seats": seats,
            "domestic_freight_lbs": 0, "domestic_mail_lbs": 0, "domestic_distance_flight": 500.0}


def make_snapshot(traffic, airports, markets=(), routes=()):
    """A Snapshot from plain lists, built the same way data.load_snapshot builds the real one."""
    monthly = pd.DataFrame([traffic_row(*t) for t in traffic])
    ap = pd.DataFrame(airports, columns=["code", "name", "city", "state", "faa_hub"]).set_index("code")
    fares = pd.DataFrame(list(markets), columns=["year", "airport_1", "airport_2", "nsmiles", "fare",
                                                 "passengers_per_day"])
    r = pd.DataFrame(list(routes), columns=["year", "us_airport", "foreign_airport", "carrier",
                                            "departures", "passengers", "distance_mi"])
    r["is_cargo"] = (r["departures"] > 0) & (r["passengers"] == 0)    # the rule in data.py
    return Snapshot(airports=ap, monthly=monthly, yearly=data.yearly_traffic(monthly),
                    international_routes=r, airfare_markets=fares, info={})


AIRPORTS = [
    ("AAA", "Alpha Airport", "Alphaville", "MA", "M"),
    ("BBB", "Beta Airport", "Betatown", "CT", "S"),
    ("CCC", "Gamma Airport", "Gammaburg", "CA", "S"),
    ("DDD", "Delta Airport", "Deltaville", "NH", "N"),
    ("EEE", "Epsilon Field", "Epsilon", "ME", None),
    ("LAX", "Los Angeles International Airport", "Los Angeles", "CA", "L"),
    ("PWM", "Portland International Jetport", "Portland", "ME", "S"),
    ("PDX", "Portland International Airport", "Portland", "OR", "M"),
]

TRAFFIC = [
    ("AAA", "2019-01", 100_000, 125_000), ("AAA", "2025-01", 200_000, 250_000, 1000, 980),
    ("AAA", "2026-01", 220_000, 250_000),          # trend: +10% passengers, LF 80% -> 88%
    ("BBB", "2019-01", 200_000, 250_000), ("BBB", "2025-01", 300_000, 400_000),
    ("CCC", "2019-01", 100_000, 200_000), ("CCC", "2025-01", 150_000, 200_000),
    ("DDD", "2019-01", 100_000, 100_000), ("DDD", "2025-01", 100_000, 125_000),
    ("EEE", "2019-01", 50_000, 60_000), ("EEE", "2025-01", 99_999, 120_000),
]

MARKETS = [   # year, airport_1, airport_2, miles, fare, passengers per day   (premium)
    (2025, "AAA", "Z1", 100, 200, 30),    # +1.0
    (2025, "AAA", "Z2", 400, 400, 10),    # +1.0
    (2025, "AAA", "Z3", 400, 100, 10),    # -0.5
    (2025, "AAA", "Z4", 100, 50, 10),     # -0.5
    (2025, "AAA", "BBB", 100, 50, 20),    # -0.5, counts for AAA and for BBB
    (2025, "Z5", "BBB", 400, 400, 20),    # +1.0 (BBB as airport_2)
    (2025, "BBB", "Z6", 400, 100, 20),    # -0.5
    (2025, "BBB", "Z7", 100, 200, 5),     # +1.0
    (2025, "BBB", "Z8", 100, 50, 5),      # -0.5
    (2025, "CCC", "Z9", 100, 200, 1), (2025, "CCC", "Z10", 100, 50, 1),
    (2025, "CCC", "Z11", 400, 400, 1), (2025, "CCC", "Z12", 400, 100, 1),
    (2025, "DDD", "Z13", 0, 999, 50),     # 0 miles: left out of the fit and of P4
    (2024, "DDD", "Z14", 100, 999, 50),   # another year: ignored
]

ROUTES = [    # year, US airport, foreign airport, carrier, departures, passengers, miles
    (2025, "AAA", "LHR", "XX", 30, 3000, 3260),   # long haul, passenger
    (2025, "AAA", "HKG", "5Y", 10, 0, 5073),      # long haul, cargo (0 passengers)
    (2025, "AAA", "CUN", "UA", 40, 5000, 1500),   # short
    (2025, "AAA", "XXX", "QQ", 20, 100, None),    # unknown distance: counted, not long haul
    (2019, "AAA", "NRT", "XX", 99, 9999, 6000),   # another year: ignored
]


@pytest.fixture
def snap():
    return make_snapshot(TRAFFIC, AIRPORTS, MARKETS, ROUTES)


# ---- Percentiles ---------------------------------------------------------------------------------

def test_percentiles_by_hand_with_ties_and_a_missing_value():
    parts = pd.DataFrame({"p1": [1, 2, 2, 4], "p2": [5, 5, 5, 5], "p3": [3, 1, 2, 4],
                          "p4": [10, np.nan, 30, 20]}, index=list("ABCD"))
    p = scoring.percentiles(parts)
    assert list(p["p1"]) == [25, 62.5, 62.5, 100]          # ranks 1, 2.5, 2.5, 4 of 4
    assert list(p["p2"]) == [62.5] * 4                      # all tied: average rank 2.5
    # P4: only 3 airports have it, so n = 3: 10 -> 1/3, 30 -> 3/3, 20 -> 2/3
    assert p.loc["A", "p4"] == pytest.approx(100 / 3)
    assert p.loc["C", "p4"] == 100 and p.loc["D", "p4"] == pytest.approx(200 / 3)
    assert math.isnan(p.loc["B", "p4"])                    # missing stays missing, never 50


def test_part_percentiles_on_the_snapshot(snap):
    t = scoring.score_table(snap)
    assert t.loc[["AAA", "BBB", "CCC", "DDD"], "p1_pct"].tolist() == [100, 62.5, 62.5, 25]
    assert t.loc[["AAA", "BBB", "CCC", "DDD"], "p2_pct"].tolist() == [87.5, 37.5, 37.5, 87.5]
    assert t.loc[["AAA", "BBB", "CCC", "DDD"], "p3_pct"].tolist() == [75, 50, 100, 25]
    assert t.loc["AAA", "p4_pct"] == 100 and t.loc["BBB", "p4_pct"] == 50


# ---- The raw parts -------------------------------------------------------------------------------

def test_growth_and_load_factor(snap):
    t = scoring.score_table(snap)
    assert t.loc["AAA", "p1"] == pytest.approx(1.0)
    assert t.loc["BBB", "p2"] == pytest.approx(0.75)        # 300,000 / 400,000


def test_seat_lag_equals_the_load_factor_trend(snap):
    t = scoring.score_table(snap)
    expected = {"AAA": 0.0, "BBB": 0.75 / 0.80 - 1, "CCC": 0.75 / 0.50 - 1, "DDD": 0.80 / 1.00 - 1}
    for code, value in expected.items():
        assert t.loc[code, "p3"] == pytest.approx(value)


# ---- P4: fare line and premium -------------------------------------------------------------------

def test_fare_line_fits_markets_on_an_exact_line():
    # fare = 10 * miles^0.5 exactly, any weights: a = ln 10, b = 0.5
    m = pd.DataFrame({"nsmiles": [100, 400, 900], "fare": [100, 200, 300],
                      "passengers_per_day": [1, 50, 7]})
    a, b = scoring.fit_fare_line(m)
    assert a == pytest.approx(math.log(10)) and b == pytest.approx(0.5)


def test_fare_line_on_the_snapshot_ignores_zero_miles_and_other_years(snap):
    a, b = scoring.fit_fare_line(scoring.fare_markets_2025(snap))
    assert a == pytest.approx(math.log(10)) and b == pytest.approx(0.5)


def test_fare_premium_is_a_passenger_weighted_average(snap):
    p = scoring.fare_premiums(snap)
    assert p.loc["AAA", "p4"] == pytest.approx(0.25)         # (30 + 10 - 5 - 5 - 10) / 80
    assert p.loc["BBB", "p4"] == pytest.approx(2.5 / 70)     # BBB as airport_1 and airport_2
    assert p.loc["AAA", "fare_markets"] == 5 and p.loc["BBB", "fare_markets"] == 5


def test_fare_premium_needs_five_markets(snap):
    p = scoring.fare_premiums(snap)
    assert p.loc["CCC", "fare_markets"] == 4 and math.isnan(p.loc["CCC", "p4"])
    assert "DDD" not in p.index                              # its only market has 0 miles


# ---- Score, missing part, ranks, floor -----------------------------------------------------------

def test_score_is_the_average_of_available_parts(snap):
    t = scoring.score_table(snap)
    assert t.loc["AAA", "score"] == pytest.approx(90.625) and t.loc["AAA", "n_parts"] == 4
    assert t.loc["BBB", "score"] == pytest.approx(50.0) and t.loc["BBB", "n_parts"] == 4
    assert t.loc["CCC", "score"] == pytest.approx(200 / 3) and t.loc["CCC", "n_parts"] == 3
    assert t.loc["DDD", "score"] == pytest.approx(137.5 / 3) and t.loc["DDD", "n_parts"] == 3
    assert list(t.index) == ["AAA", "CCC", "BBB", "DDD"]
    assert list(t["national_rank"]) == [1, 2, 3, 4]


def test_missing_part_is_reported_as_3_of_4(snap):
    r = scoring.airport_score(snap, "CCC")
    assert r["status"] == "ok" and r["score"] == 66.7 and r["n_parts"] == 3
    assert r["based_on"].startswith("based on 3 of 4 parts")
    assert r["parts"]["p4"]["raw_pct"] is None and r["parts"]["p4"]["fare_markets_2025"] == 4
    assert "4 fare market(s)" in r["parts"]["p4"]["missing_because"]


def test_equal_scores_share_a_rank():
    # A1 and A2 have identical traffic, so identical scores: ranks 1, 1, 3
    traffic = [(c, m, p, s) for c in ("A1", "A2") for m, p, s in
               [("2019-01", 100_000, 100_000), ("2025-01", 300_000, 310_000)]]
    traffic += [("A3", "2019-01", 100_000, 100_000), ("A3", "2025-01", 120_000, 200_000)]
    s = make_snapshot(traffic, [(c, c, c, "MA", None) for c in ("A1", "A2", "A3")])
    assert scoring.score_table(s)["national_rank"].tolist() == [1, 1, 3]


def test_floor_100000_is_in_and_99999_is_out(snap):
    assert scoring.airport_score(snap, "DDD")["status"] == "ok"
    r = scoring.airport_score(snap, "EEE")
    assert r["status"] == "out_of_scope" and r["passengers_2025"] == 99_999 and r["floor"] == 100_000
    assert "score" not in r and "national_rank" not in r
    assert r["traffic"]["passengers_2019"] == 50_000           # raw traffic may still be shown


def test_known_airport_without_traffic_is_out_of_scope_not_unknown(snap):
    r = scoring.airport_score(snap, "PWM")                    # decision 17
    assert r["status"] == "out_of_scope" and r["passengers_2025"] == 0


def test_result_carries_periods_and_sources(snap):
    r = scoring.airport_score(snap, "AAA")
    assert r["periods"]["current_year"].startswith("CY2025") and "traffic" in r["sources"]
    assert r["based_on"] == "based on 4 of 4 parts"
    assert r["national_rank"] == 1 and r["ranked_airports"] == 4


# ---- Region ranking and comparison ---------------------------------------------------------------

def test_region_filters_the_national_list_and_keeps_national_ranks(snap):
    r = scoring.rank_airports(snap, region="new england")
    got = [(a["code"], a["national_rank"], a["regional_rank"]) for a in r["airports"]]
    assert got == [("AAA", 1, 1), ("BBB", 3, 2), ("DDD", 4, 3)]   # CCC is in CA
    assert r["airports"][0]["score"] == scoring.airport_score(snap, "AAA")["score"]
    assert "2 smaller airport(s)" in r["scope_note"]               # EEE and PWM


def test_region_as_states_and_unknown_region(snap):
    assert [a["code"] for a in scoring.rank_airports(snap, states=["ca"])["airports"]] == ["CCC"]
    assert scoring.rank_airports(snap, region="Mars")["status"] == "error"


def test_ranking_and_comparison_show_passengers_next_to_the_score(snap):
    # decision 20: the score is pressure, not size, so the size is always shown beside it
    ranked = scoring.rank_airports(snap)["airports"]
    assert [(a["code"], a["passengers_2025"]) for a in ranked][:2] == [("AAA", 200_000), ("CCC", 150_000)]
    compared = scoring.compare_airports(snap, ["BBB", "DDD"])["airports"]
    assert [a["passengers_2025"] for a in compared] == [300_000, 100_000]
    assert all("score" in a for a in compared)


def test_comparison_keeps_the_order_asked(snap):
    r = scoring.compare_airports(snap, ["DDD", "AAA", "XYZ"])
    assert [a.get("code", a.get("query")) for a in r["airports"]] == ["DDD", "AAA", "XYZ"]
    assert r["airports"][2]["status"] == "not_found"


# ---- Finding airports ----------------------------------------------------------------------------

def test_unknown_code_returns_not_found_with_suggestions(snap):
    r = scoring.airport_score(snap, "XYZ")
    assert r["status"] == "not_found" and "score" not in r
    assert scoring.resolve_airport(snap, "PWX")["suggestions"][0]["code"] == "PWM"   # spelled alike


def test_place_name_gives_suggestions_but_is_never_guessed(snap):
    r = scoring.resolve_airport(snap, "Portland")
    assert r["status"] == "not_found"
    assert {s["code"] for s in r["suggestions"]} == {"PWM", "PDX"}


def test_la_resolves_to_lax_with_a_note(snap):
    for text in ["LA", "los angeles", "  Los   Angeles "]:
        r = scoring.resolve_airport(snap, text)
        assert r["code"] == "LAX" and all(c in r["note"] for c in ("BUR", "LGB", "ONT"))
    assert scoring.airport_score(snap, "LA")["note"].startswith("'LA'")
    assert scoring.resolve_airport(snap, "Santa Ana")["status"] == "not_found"   # no SNA in this snapshot


# ---- Long haul and the 2026 trend ----------------------------------------------------------------

def test_long_haul_share_and_range(snap):
    r = scoring.long_haul_share(snap, "AAA")
    # 2025 flights: 30 + 10 + 40 + 20 = 100; long haul 30 + 10 = 40 -> 40%
    assert r["international_flights"] == 100 and r["long_haul_flights"] == 40
    assert r["long_haul_share_of_international_pct"] == 40.0
    assert r["long_haul_cargo_flights"] == 10 and r["long_haul_passenger_flights"] == 30
    assert r["international_flights_without_distance"] == 20
    # r495 2025: 1000 departures, 980 domestic, 20 international.
    # lower = 20 * 0.4 / 1000 = 0.8%; upper = (100/2 * 0.4) / (980 + 50) = 20 / 1030 = 1.94%
    assert r["share_of_all_departures_range_pct"] == [0.8, 1.9]


def test_long_haul_without_international_flights(snap):
    r = scoring.long_haul_share(snap, "BBB")
    assert r["international_flights"] == 0 and r["long_haul_share_of_international_pct"] is None
    assert r["share_of_all_departures_range_pct"] == [0.0, 0.0]


def test_trend_2026_compares_the_same_months(snap):
    t = scoring.trend_2026(snap, "AAA")
    assert t["period"] == "Jan 2026 vs Jan 2025" and t["in_score"] is False
    assert t["passengers_2025"] == 200_000 and t["passengers_2026"] == 220_000
    assert t["passengers_change_pct"] == 10.0
    assert t["load_factor_2025_pct"] == 80.0 and t["load_factor_2026_pct"] == 88.0


# ---- Smoke test on the committed snapshot: the values quoted in docs/spec.md ---------------------

def test_real_snapshot_matches_the_spec():
    real = data.load_snapshot()
    a, b = scoring.fit_fare_line(scoring.fare_markets_2025(real))
    assert round(a, 4) == 3.3817 and round(b, 4) == 0.2977
    t = scoring.score_table(real)
    assert len(t) == 233 and (t["n_parts"] == 4).sum() == 117
    assert round(t.loc["SFO", "p4"], 3) == 0.118 and t.loc["SFO", "fare_markets"] == 68
    ne = scoring.rank_airports(real, region="New England")
    # 10 airports: MVY had 87,587 passengers in CY2025, below the floor (the spec's list of 11 named it)
    assert sorted(x["code"] for x in ne["airports"]) == sorted(
        ["BOS", "BDL", "PVD", "PWM", "HVN", "BTV", "MHT", "BGR", "ACK", "ORH"])
    assert scoring.airport_score(real, "MVY")["status"] == "out_of_scope"
    anc = scoring.long_haul_share(real, "ANC")
    assert anc["long_haul_share_of_international_pct"] == 99.1
    assert anc["share_of_all_departures_range_pct"] == [15.8, 20.6]
    assert scoring.airport_score(real, "PSM")["status"] == "out_of_scope"
