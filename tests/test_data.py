# test_data.py - code checks for the snapshot loader. No network: a tiny hand-written fixture in
# tests/fixtures/snapshot/, plus one smoke test that reads the committed data/ snapshot.
# Run: .venv\Scripts\python -m pytest tests -v

import shutil
from pathlib import Path

import pytest

from airport import data

FIXTURE = Path(__file__).parent / "fixtures" / "snapshot"


@pytest.fixture
def snap():
    return data.load_snapshot(FIXTURE)


def year_row(snap, code, year):
    y = snap.yearly
    return y[(y["code"] == code) & (y["year"] == year)].iloc[0]


def test_yearly_sums_the_months(snap):
    aaa = year_row(snap, "AAA", 2025)
    assert aaa["months"] == 2
    assert aaa["total_passengers"] == 910 and aaa["total_seats"] == 1100 and aaa["total_departures"] == 11
    assert year_row(snap, "AAA", 2026)["months"] == 1          # a partial year is visible


def test_load_factor_is_passengers_over_seats_not_an_average_of_months(snap):
    # Jan: 10 / 100 = 10%, Feb: 900 / 1000 = 90%. The average of the two would be 50%, which is wrong:
    # the year carried 910 passengers on 1,100 seats.
    assert year_row(snap, "AAA", 2025)["total_load_factor"] == pytest.approx(910 / 1100)


def test_distance_is_weighted_by_departures(snap):
    # 1 flight of 100 mi and 10 flights of 500 mi: (100 + 5000) / 11, not (100 + 500) / 2
    assert year_row(snap, "AAA", 2025)["total_distance_flight"] == pytest.approx(5100 / 11)


def test_international_is_total_minus_domestic(snap):
    aaa = year_row(snap, "AAA", 2025)
    assert aaa["international_departures"] == 3
    assert aaa["international_passengers"] == 300 and aaa["international_seats"] == 300
    assert aaa["international_freight_lbs"] == 30
    assert aaa["international_load_factor"] == pytest.approx(1.0)


def test_no_seats_gives_an_empty_load_factor_not_a_crash(snap):
    # BBB is cargo only: 0 seats, so the load factor is missing rather than a division by zero
    import math
    assert math.isnan(year_row(snap, "BBB", 2025)["total_load_factor"])


def test_codes_are_upper_case_and_airports_are_indexed_by_code(snap):
    assert list(snap.airports.index) == ["AAA", "BBB"]           # "bbb" in the file
    assert snap.airports.loc["AAA", "state"] == "MA"


def test_zero_passenger_carrier_route_is_cargo(snap):
    routes = snap.international_routes.set_index("carrier")
    assert routes.loc["5Y", "is_cargo"]                            # 20 flights, 0 passengers
    assert not routes.loc["XX", "is_cargo"]                        # passenger flights
    assert not routes.loc["ZZ", "is_cargo"]                        # no flights at all: not cargo either


def test_latest_month_per_source(snap):
    assert data.latest_months(snap.info) == {"traffic": "2026-01", "airfare": "2026-Q1"}


def test_missing_column_names_the_file_and_the_column(tmp_path):
    shutil.copytree(FIXTURE, tmp_path, dirs_exist_ok=True)
    path = tmp_path / "airfare_markets.csv"
    lines = path.read_text().splitlines()
    path.write_text("\n".join(line.rsplit(",", 1)[0] for line in lines) + "\n")   # drop fare_low
    with pytest.raises(ValueError, match="airfare_markets.csv is missing column.*fare_low"):
        data.load_snapshot(tmp_path)


def test_missing_file_is_a_clear_error(tmp_path):
    shutil.copytree(FIXTURE, tmp_path, dirs_exist_ok=True)
    (tmp_path / "traffic_monthly.csv").unlink()
    with pytest.raises(ValueError, match="traffic_monthly.csv"):
        data.load_snapshot(tmp_path)


def test_the_committed_snapshot_loads():
    # Reads data/ (committed files), never the network
    snap = data.load_snapshot()
    assert {"BOS", "ANC", "LAX", "SNA", "SFO"} <= set(snap.airports.index)
    bos = year_row(snap, "BOS", snap.info["current_year"])
    assert bos["months"] == 12 and bos["total_passengers"] > 20_000_000
    assert snap.international_routes["is_cargo"].any()
