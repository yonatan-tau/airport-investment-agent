# data.py - reads the data snapshot in data/ (built by scripts/fetch_data.py) and returns clean tables.
# No network, no scoring: this only loads, types and rolls up the numbers. Scoring comes later.
#
#   snap = load_snapshot()
#   snap.airports              one row per airport, indexed by code (name, state, lat/lon, FAA hub, FAA counts)
#   snap.monthly               r495 traffic per airport per month (total and domestic)
#   snap.yearly                the same per airport per year, plus international = total - domestic,
#                              load factors and average flight distance
#   snap.international_routes  per year x US airport x foreign airport x carrier, plus is_cargo
#   snap.airfare_markets       per year x airport pair
#   snap.info                  snapshot_info.json: fetch date, latest month per source, notes
#
# The tables are cached and shared: treat them as read-only (use .copy() before changing one).

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

MEASURES = ["departures", "passengers", "seats", "freight_lbs", "mail_lbs"]   # counts: they add up
SCOPES = ["total", "domestic"]

# Every file and the columns the rest of the code relies on. A missing one is a clear error.
REQUIRED = {
    "airports": ["code", "name", "city", "state", "lat", "lon", "faa_hub",
                 "faa_enplanements_2025", "faa_enplanements_2024", "faa_enplanements_2019",
                 "faa_enplanements_2018", "cargo_landed_weight_lbs_2025", "cargo_landed_weight_lbs_2024"],
    "traffic_monthly": ["code", "year", "month"] + [f"{s}_{m}" for s in SCOPES for m in MEASURES + ["distance_flight"]],
    "international_routes": ["year", "us_airport", "foreign_airport", "carrier", "carriergroup",
                             "departures", "passengers", "seats", "freight_lbs", "distance_mi"],
    "airfare_markets": ["year", "airport_1", "airport_2", "nsmiles", "quarters", "passengers_per_day",
                        "fare", "large_carrier", "large_carrier_share", "fare_low"],
}
CODE_COLUMNS = ["code", "us_airport", "foreign_airport", "airport_1", "airport_2", "carrier"]


@dataclass(frozen=True)
class Snapshot:
    airports: pd.DataFrame
    monthly: pd.DataFrame
    yearly: pd.DataFrame
    international_routes: pd.DataFrame
    airfare_markets: pd.DataFrame
    info: dict


def read_table(folder, name):
    """One CSV -> DataFrame, with the required columns checked and codes as upper-case text."""
    path = Path(folder) / f"{name}.csv"
    if not path.exists():
        raise ValueError(f"snapshot file missing: {path} (run scripts/fetch_data.py)")
    # Codes are text: keep_default_na=False so a code is never read as "missing"; only empty cells are.
    df = pd.read_csv(path, keep_default_na=False, na_values=[""],
                     dtype={c: str for c in CODE_COLUMNS})
    missing = [c for c in REQUIRED[name] if c not in df.columns]
    if missing:
        raise ValueError(f"{path.name} is missing column(s): {', '.join(missing)}")
    for c in CODE_COLUMNS:
        if c in df.columns:
            df[c] = df[c].str.strip().str.upper()
    return df


def yearly_traffic(monthly):
    """Months -> years, per airport. Counts are summed; ratios are recomputed from the sums.

    The load factor is total passengers / total seats for the year, NOT the average of the
    monthly load factors (a quiet month would count as much as a busy one). The average flight
    distance is weighted by departures for the same reason. `months` shows how many months a
    year has, so a partial year (2026) is easy to spot."""
    m = monthly.copy()
    for s in SCOPES:
        m[f"{s}_dist_x_dep"] = m[f"{s}_distance_flight"].fillna(0) * m[f"{s}_departures"]
    sums = [f"{s}_{x}" for s in SCOPES for x in MEASURES + ["dist_x_dep"]]
    y = m.groupby(["code", "year"]).agg(months=("month", "nunique"), **{c: (c, "sum") for c in sums})

    for x in MEASURES:   # international has no column of its own in r495: it is total - domestic
        y[f"international_{x}"] = y[f"total_{x}"] - y[f"domestic_{x}"]
    for s in SCOPES + ["international"]:
        seats = y[f"{s}_seats"]
        y[f"{s}_load_factor"] = y[f"{s}_passengers"] / seats.where(seats > 0)   # empty when no seats
    for s in SCOPES:
        deps = y[f"{s}_departures"]
        y[f"{s}_distance_flight"] = y[f"{s}_dist_x_dep"] / deps.where(deps > 0)
    return y.drop(columns=[f"{s}_dist_x_dep" for s in SCOPES]).reset_index()


@lru_cache(maxsize=4)
def load_snapshot(folder=DATA_DIR):
    """Read every snapshot file once and return a Snapshot. Raises ValueError if anything is missing."""
    folder = Path(folder)
    info_path = folder / "snapshot_info.json"
    if not info_path.exists():
        raise ValueError(f"snapshot file missing: {info_path} (run scripts/fetch_data.py)")
    info = json.loads(info_path.read_text(encoding="utf-8"))

    airports = read_table(folder, "airports").set_index("code")
    monthly = read_table(folder, "traffic_monthly")
    routes = read_table(folder, "international_routes")
    # Rule of thumb (see snapshot_info notes): a carrier-route with flights but no passengers is
    # a cargo flight. Belly cargo on passenger flights counts as passenger.
    routes["is_cargo"] = (routes["departures"] > 0) & (routes["passengers"] == 0)
    airfare = read_table(folder, "airfare_markets")

    return Snapshot(airports=airports, monthly=monthly, yearly=yearly_traffic(monthly),
                    international_routes=routes, airfare_markets=airfare, info=info)


def latest_months(info):
    """{source: latest month or quarter it has}, e.g. {"traffic": "2026-08", "airfare": "2026-Q1", ...}."""
    return {name: source["latest"] for name, source in info["sources"].items()}
