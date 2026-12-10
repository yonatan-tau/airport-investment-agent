# test_tools.py - code checks for airport/tools.py. No network, no model.
# Runs on the committed data/ snapshot; the expected values are the "scoring run 2026-12-10" values
# in docs/scenarios.md.
# Run: .venv\Scripts\python -m pytest tests -v

import json

import pytest

from airport import scoring, tools
from airport.tools import run_tool


def is_error(result):
    return result["status"] == "error"


# ---- The three pieces stay in sync -------------------------------------------------------------

def test_schemas_and_functions_match():
    assert [s["name"] for s in tools.TOOL_SCHEMAS] == list(tools.TOOL_FUNCTIONS)
    for schema in tools.TOOL_SCHEMAS:
        assert schema["description"]
        assert set(schema["parameters"].get("required", [])) <= set(schema["parameters"]["properties"])


# ---- run_tool never raises and rejects bad calls ------------------------------------------------

@pytest.mark.parametrize("name, args", [
    ("no_such_tool", {}),
    ("get_airport_score", {"airport": "BOS", "year": 2024}),     # unknown argument
    ("get_airport_score", {}),                                    # missing argument
    ("get_airport_score", {"airport": ""}),                       # empty counts as missing
    ("get_airport_score", {"airport": 123}),                      # wrong type
    ("compare_airports", {"airports": "LAX, SNA"}),               # a string, not a list
    ("compare_airports", {"airports": ["LAX"]}),                  # too few
    ("compare_airports", {"airports": ["A", "B", "C", "D", "E", "F", "G"]}),   # too many
    ("rank_airports", {"limit": 2.5}),                            # not a whole number
    ("rank_airports", {"limit": 0}),
    ("rank_airports", {"region": "Mars"}),                        # unknown region
    ("rank_airports", {"region": "New England", "states": ["CT"]}),   # both
])
def test_bad_calls_become_errors(name, args):
    result = run_tool(name, args)
    assert is_error(result) and result["message"]


def test_a_crashing_tool_becomes_an_error(monkeypatch):
    def boom(snap, query):
        raise RuntimeError("disk on fire")
    monkeypatch.setattr(scoring, "airport_score", boom)
    result = run_tool("get_airport_score", {"airport": "BOS"})
    assert is_error(result) and "RuntimeError" in result["message"]


def test_whole_float_limit_is_accepted():
    """Gemini sends integers as floats (10.0)."""
    result = run_tool("rank_airports", {"limit": 3.0})
    assert result["status"] == "ok" and len(result["airports"]) == 3
    assert result["shown"] == "top 3 of 233"


def test_national_ranking_defaults_to_top_10_and_caps_at_50():
    assert len(run_tool("rank_airports", {})["airports"]) == 10
    assert len(run_tool("rank_airports", {"limit": 500})["airports"]) == tools.MAX_LIMIT


# ---- R4: periods, sources, snapshot, N of 4; and JSON-safe ----------------------------------------

@pytest.mark.parametrize("name, args", [
    ("rank_airports", {"region": "New England"}),
    ("get_airport_score", {"airport": "SFO"}),
    ("get_airport_score", {"airport": "XYZ"}),     # not_found
    ("get_airport_score", {"airport": "PSM"}),     # out_of_scope
    ("compare_airports", {"airports": ["LA", "Santa Ana"]}),
    ("long_haul_share", {"airport": "ANC"}),
])
def test_every_result_has_context_and_is_json_safe(name, args):
    result = run_tool(name, args)
    assert not is_error(result)
    assert result["periods"] and result["sources"]
    assert result["snapshot"]["fetched_on"] == "2026-12-10"
    assert result["snapshot"]["latest_data"]["traffic"] == "2026-08"
    json.dumps(result, allow_nan=False)            # raises on NaN or numpy types


# ---- The scenario values --------------------------------------------------------------------------

def test_new_england_ranking_s1():
    result = run_tool("rank_airports", {"region": "New England"})
    codes = [a["code"] for a in result["airports"]]
    assert codes == ["HVN", "BTV", "PWM", "ACK", "BGR", "BOS", "BDL", "PVD", "ORH", "MHT"]
    first = result["airports"][0]
    assert (first["score"], first["national_rank"], first["regional_rank"], first["n_parts"]) == (71.7, 30, 1, 3)
    assert first["passengers_2025"] == 737_818 and first["based_on"].startswith("based on 3 of 4")
    assert all("passengers_2025" in a and "based_on" in a for a in result["airports"])


def test_bdl_matches_the_ranking_s5():
    result = run_tool("get_airport_score", {"airport": "bdl"})
    assert (result["score"], result["national_rank"], result["n_parts"]) == (43.4, 156, 4)
    assert result["traffic"]["passengers_2025"] == 3_289_186


def test_la_and_santa_ana_s2():
    result = run_tool("compare_airports", {"airports": ["LA", "Santa Ana"]})
    lax, sna = result["airports"]
    assert (lax["code"], sna["code"]) == ("LAX", "SNA")
    assert "BUR" in lax["note"] and "LGB" in lax["note"] and "ONT" in lax["note"]
    assert (lax["score"], lax["national_rank"]) == (42.8, 161)
    assert (sna["score"], sna["national_rank"]) == (52.4, 112)
    assert lax["traffic"]["departures_2025"] == 274_058


def test_anchorage_long_haul_s3():
    result = run_tool("long_haul_share", {"airport": "ANC"})
    assert result["long_haul_share_of_international_pct"] == 99.1
    assert result["share_of_all_departures_range_pct"] == [15.8, 20.6]
    assert result["long_haul_cargo_flights"] == 35_104 and result["long_haul_passenger_flights"] == 3_361
    assert "not a score" in result["score_parts"]


def test_sfo_s4():
    result = run_tool("get_airport_score", {"airport": "SFO"})
    assert (result["score"], result["national_rank"], result["n_parts"]) == (61.3, 72, 4)
    assert result["parts"]["p4"]["raw_pct"] == 11.8 and result["parts"]["p4"]["fare_markets_2025"] == 68


def test_unknown_code_s7():
    result = run_tool("get_airport_score", {"airport": "XYZ"})
    assert result["status"] == "not_found" and "score" not in result
    assert tools.tool_status(result) == "not_found"


def test_below_the_floor_s8():
    result = run_tool("get_airport_score", {"airport": "PSM"})
    assert result["status"] == "out_of_scope" and result["passengers_2025"] == 85_102
    assert "score" not in result and "national_rank" not in result


# ---------- The key numbers table (decision 28) ----------
# The numbers the agent used to leave out in the evals (S2, S3, S4) must be in the code-built table.

def test_key_table_sfo_s4():
    table = run_tool("get_airport_score", {"airport": "SFO"})["key_table"]
    for shown in ["61.3 (based on 4 of 4 parts)", "72 of 233", "26,493,111", "27,877,799",
                  "190,130", "213,016", "-5.0% (percentile 17.6)", "82.3%", "11.8%", "| 68 |"]:
        assert shown in table, shown


def test_key_table_la_vs_santa_ana_s2():
    table = run_tool("compare_airports", {"airports": ["LA", "Santa Ana"]})["key_table"]
    assert table.index("LAX") < table.index("SNA")          # columns in the order asked
    for shown in ["36,790,362", "43,381,770", "5,532,646", "5,216,290", "81.6%", "79.7%",
                  "274,058", "329,493", "51,256", "47,965", "-15.2%", "6.1%"]:
        assert shown in table, shown


def test_key_table_compare_keeps_not_found_and_out_of_scope_columns():
    table = run_tool("compare_airports", {"airports": ["PSM", "XYZ"]})["key_table"]
    assert "no score: below the 100,000-passenger floor" in table and "85,102" in table
    assert "not found: 'XYZ'" in table


def test_key_table_anchorage_s3():
    table = run_tool("long_haul_share", {"airport": "ANC"})["key_table"]
    for shown in ["3,000 statute miles", "99.1%", "38,465", "35,104", "3,361", "38,809", "67,302",
                  "15.8% to 20.6%", "88,001 / 73,934 / 14,067"]:
        assert shown in table, shown


def test_key_table_missing_part_is_said_not_filled():
    table = run_tool("get_airport_score", {"airport": "HVN"})["key_table"]
    assert "based on 3 of 4 parts" in table and "missing: 3 fare market(s), at least 5 needed" in table


@pytest.mark.parametrize("name, args", [
    ("rank_airports", {"region": "New England"}),       # the model writes the ranking table itself
    ("get_airport_score", {"airport": "XYZ"}),          # not_found
    ("get_airport_score", {"airport": "PSM"}),          # out_of_scope (S8 already passes)
    ("get_airport_score", {}),                          # error
])
def test_no_key_table(name, args):
    assert "key_table" not in run_tool(name, args)
