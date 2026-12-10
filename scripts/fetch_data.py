# fetch_data.py - builds the data snapshot the agent reads (decision 1: a snapshot, not live calls).
# Run from the project root:   .venv\Scripts\python scripts\fetch_data.py
#        rebuild without network, from the answers saved last time:   ... fetch_data.py --use-cache
#
# What it does:
#   1. Calls the public Socrata APIs (data.transportation.gov) and downloads the FAA and OurAirports
#      files, one request at a time, with retries. Raw answers are saved in data/raw/ (gitignored).
#   2. Turns them into 4 small CSV tables in data/ (committed, so the agent works offline):
#        airports.csv               one row per airport: name, state, coordinates, FAA hub class and counts
#        traffic_monthly.csv        r495 T-100 by origin airport, per month: departures, seats, passengers...
#        international_routes.csv   international T-100 per year x US airport x foreign airport x carrier
#        airfare_markets.csv        Consumer Airfare Report, per year x airport pair
#      plus data/snapshot_info.json (fetch date, latest month per source, row counts, URLs, known limits).
#   3. Runs sanity checks (check()) BEFORE writing anything. A failed check stops the script with a
#      message, and the old snapshot stays untouched.
#
# Time windows (decision 9): CY2025 is the current period, compared with CY2019 and CY2024.
# r495 also keeps Jan-Aug 2026 for a "latest trend" line. Sources end at different months,
# which is why the headline uses a calendar year that every source covers fully.

import argparse
import json
import math
import sys
import time
from datetime import date
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
API_CACHE = RAW_DIR / "api"

YEARS = (2019, 2024, 2025)        # full calendar years kept in every table
YTD_YEAR = 2026                   # r495 only: the months published so far, for the trend line
CURRENT, BASE = 2025, 2019
SNAPSHOT_FLOOR = 2_500            # passengers in 2019 or 2025; FAA's "commercial service" threshold.
                                  # The 100k scope floor (decision 7) is applied later, by scoring.
SCOPE_FLOOR = 100_000             # used here only to decide which checks are strict
LONG_HAUL_MI = 3_000
NEW_ENGLAND = ["CT", "MA", "ME", "NH", "RI", "VT"]
US_COUNTRIES = ["US", "PR", "VI", "GU", "AS", "MP"]   # OurAirports codes for the US and its territories

SOCRATA = "https://data.transportation.gov/resource/{}.json"
DATASETS = {
    "traffic": "r495-tyji",           # AFF T-100 segment summary by origin airport (domestic + total)
    "intl_departures": "innc-gbgc",   # international T-100, one table per measure
    "intl_passengers": "xgub-n9bw",
    "intl_seats": "bpdu-tujd",
    "intl_freight": "u4sg-r5vg",
    "airfare": "tfrh-tu9e",           # Consumer Airfare Report, Table 1a (airport-pair markets)
}
FAA = "https://www.faa.gov/airports/planning_capacity/passenger_allcargo_stats/passenger/"
FAA_OLD = "https://www.faa.gov/sites/faa.gov/files/airports/planning_capacity/passenger_allcargo_stats/passenger/"
DOWNLOADS = {
    "faa_cy2025_cs_enplanements.xlsx": FAA + "arp-cy2025-commercial-service-enplanements.xlsx",
    "faa_cy2019_cs_enplanements.xlsx": FAA_OLD + "cy19-commercial-service-enplanements.xlsx",
    "faa_cy2025_cargo.xlsx": FAA + "ARP-CY2025-all-cargo-airports.xlsx",
    "ourairports_airports.csv": "https://davidmegginson.github.io/ourairports-data/airports.csv",
}

# Both counts are numeric in the r495 table. distance_flight is an AVERAGE per flight, so it is
# combined weighted by departures, never summed.
TRAFFIC_MEASURES = ["departures", "passengers", "seats", "freight_lbs", "mail_lbs"]
TRAFFIC_COLUMNS = {f"{scope}_{m}": f"{scope}_{m}" for scope in ("total", "domestic") for m in TRAFFIC_MEASURES}
TRAFFIC_COLUMNS["total_distance_flight_sm"] = "total_distance_flight"     # the API names them differently
TRAFFIC_COLUMNS["domestic_distance_flight"] = "domestic_distance_flight"


# ---------- 1. HTTP: polite, one request at a time, retries on resets ----------

SESSION = requests.Session()
SESSION.headers["User-Agent"] = "airport-investment-agent data snapshot script (python-requests)"
PAUSE_SECONDS = 1.0               # between requests: no parallel hammering
RETRY_WAITS = (2, 5, 15)          # seconds before retry 1, 2, 3


def get_with_retry(url, params=None, timeout=180):
    """GET a URL. Retries on connection resets, timeouts, 429 and 5xx; raises after the last try."""
    for attempt in range(len(RETRY_WAITS) + 1):
        time.sleep(PAUSE_SECONDS)
        try:
            r = SESSION.get(url, params=params, timeout=timeout)
            if r.status_code == 429 or r.status_code >= 500:
                problem = f"HTTP {r.status_code}"
            else:
                r.raise_for_status()      # 4xx other than 429 means our request is wrong: no retry
                return r
        except (requests.ConnectionError, requests.Timeout, requests.exceptions.ChunkedEncodingError) as e:
            problem = type(e).__name__
        if attempt < len(RETRY_WAITS):
            print(f"    {problem}, retrying in {RETRY_WAITS[attempt]} s")
            time.sleep(RETRY_WAITS[attempt])
    raise RuntimeError(f"giving up on {url} after {len(RETRY_WAITS) + 1} tries (last: {problem})")


def soql_all(name, dataset, query, page=50_000):
    """Run a SoQL query and return every row, page by page. The query needs an ORDER BY so the
    pages don't overlap. The answer is saved to data/raw/api/<name>.json for --use-cache."""
    rows = []
    while True:
        paged = f"{query} LIMIT {page} OFFSET {len(rows)}"
        batch = get_with_retry(SOCRATA.format(dataset), params={"$query": paged}).json()
        rows += batch
        print(f"    {name}: {len(rows):,} rows")
        if len(batch) < page:
            break
    API_CACHE.mkdir(parents=True, exist_ok=True)
    (API_CACHE / f"{name}.json").write_text(json.dumps(rows), encoding="utf-8")
    return rows


def download(filename, url):
    r = get_with_retry(url)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    (RAW_DIR / filename).write_bytes(r.content)
    print(f"    {filename}: {len(r.content):,} bytes")


# ---------- 2. Fetch (or read the saved answers) ----------

def year_list(years):
    return ", ".join(str(y) for y in years)


def queries():
    """name -> (dataset, SoQL). Every query that the snapshot is built from, in one place."""
    t_cols = ", ".join(["origin_airport_code", "origin_airport_name", "reporting_month"] + list(TRAFFIC_COLUMNS))
    r495_years = ", ".join(f"'{y}'" for y in YEARS + (YTD_YEAR,))   # r495 stores the year as text
    q = {"traffic": (DATASETS["traffic"],
                     f"SELECT {t_cols} WHERE year in ({r495_years}) ORDER BY origin_airport_code, reporting_month, origin_airport_id")}
    for measure in ("departures", "passengers", "seats", "freight"):
        ds = DATASETS[f"intl_{measure}"]
        keys = "year, usg_apt, fg_apt, carrier, carriergroup"
        # Socrata adds the months up on its side, so only one row per year x route x carrier comes back
        q[f"intl_{measure}"] = (ds, f"SELECT {keys}, sum(total) AS value WHERE year in ({year_list(YEARS)}) "
                                    f"GROUP BY {keys} ORDER BY {keys}")
        # which months exist: shows the latest month and that every year is complete
        q[f"intl_{measure}_months"] = (ds, f"SELECT year, month WHERE year >= {BASE} GROUP BY year, month ORDER BY year, month")
    q["airfare"] = (DATASETS["airfare"],
                    "SELECT year, quarter, airport_1, airport_2, nsmiles, passengers, fare, carrier_lg, large_ms, fare_low "
                    f"WHERE year in ({year_list(YEARS)}) ORDER BY year, quarter, airport_1, airport_2")
    q["airfare_quarters"] = (DATASETS["airfare"],
                             f"SELECT year, quarter WHERE year >= {BASE} GROUP BY year, quarter ORDER BY year, quarter")
    return q


def fetch_all(use_cache):
    """Return {name: list of rows} for every query. Downloads the files too (unless use_cache)."""
    answers = {}
    for name, (dataset, query) in queries().items():
        cached = API_CACHE / f"{name}.json"
        if use_cache:
            if not cached.exists():
                sys.exit(f"--use-cache: {cached} is missing; run once without --use-cache")
            answers[name] = json.loads(cached.read_text(encoding="utf-8"))
        else:
            print(f"  API {dataset}: {name}")
            answers[name] = soql_all(name, dataset, query)
    if use_cache:
        meta = json.loads((API_CACHE / "fetch_meta.json").read_text(encoding="utf-8"))
    else:
        for filename, url in DOWNLOADS.items():
            print(f"  download {url}")
            download(filename, url)
        meta = {"fetched_on": date.today().isoformat()}
        (API_CACHE / "fetch_meta.json").write_text(json.dumps(meta), encoding="utf-8")
    return answers, meta


# ---------- 3. Turn the answers into tables ----------

def miles(lat1, lon1, lat2, lon2):
    """Great-circle distance in statute miles (haversine, Earth radius 3,958.8 mi)."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi, dlmb = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 2 * 3958.8 * math.asin(math.sqrt(a))


def build_traffic(rows):
    """r495 rows -> one row per airport per month, filtered to the snapshot floor."""
    df = pd.DataFrame(rows).rename(columns=TRAFFIC_COLUMNS)
    df = df.rename(columns={"origin_airport_code": "code", "origin_airport_name": "name"})
    numbers = list(TRAFFIC_COLUMNS.values())
    df[numbers] = df[numbers].apply(pd.to_numeric).fillna(0)
    df["month"] = df["reporting_month"].str[:7]          # "2025-03-01T00:00:00.000" -> "2025-03"
    df["year"] = df["month"].str[:4].astype(int)

    # If an airport code appears twice in one month (two airport ids), add the counts up and
    # weight the average distance by departures.
    for scope in ("total", "domestic"):
        df[f"{scope}_dist_x_dep"] = df[f"{scope}_distance_flight"] * df[f"{scope}_departures"]
    sums = [c for c in numbers if "distance" not in c] + ["total_dist_x_dep", "domestic_dist_x_dep"]
    df = df.groupby(["code", "year", "month"], as_index=False).agg({**{c: "sum" for c in sums}, "name": "first"})
    for scope in ("total", "domestic"):
        deps = df[f"{scope}_departures"]
        df[f"{scope}_distance_flight"] = (df[f"{scope}_dist_x_dep"] / deps.where(deps > 0)).round(1)

    # Snapshot floor: keep airports with at least 2,500 passengers in 2019 or in 2025
    yearly = df[df["year"].isin([BASE, CURRENT])].groupby(["code", "year"])["total_passengers"].sum()
    keep = set(yearly[yearly >= SNAPSHOT_FLOOR].index.get_level_values("code"))
    df = df[df["code"].isin(keep)]

    columns = ["code", "year", "month"] + [f"{s}_{m}" for s in ("total", "domestic")
                                           for m in TRAFFIC_MEASURES + ["distance_flight"]]
    counts = [f"{s}_{m}" for s in ("total", "domestic") for m in TRAFFIC_MEASURES]
    df[counts] = df[counts].round().astype("int64")      # whole numbers: "163948", not "163948.0"
    names = df.groupby("code")["name"].last()             # the latest published name
    return df[columns].sort_values(["code", "month"]).reset_index(drop=True), names


def load_ourairports():
    oa = pd.read_csv(RAW_DIR / "ourairports_airports.csv", keep_default_na=False, na_values=[""],
                     usecols=["type", "name", "latitude_deg", "longitude_deg", "iso_country", "iso_region",
                              "municipality", "scheduled_service", "iata_code", "local_code"])
    # When a code appears twice, prefer the airport with scheduled service, then the biggest type
    size = {"large_airport": 0, "medium_airport": 1, "small_airport": 2}
    oa["rank"] = (oa["scheduled_service"] != "yes") * 10 + oa["type"].map(size).fillna(5)
    return oa.sort_values("rank")


def coordinates_by_iata(oa):
    """IATA code -> (lat, lon), worldwide: used for international route distances."""
    world = oa.dropna(subset=["iata_code"]).drop_duplicates("iata_code").set_index("iata_code")
    return world[["latitude_deg", "longitude_deg"]]


def build_airports(codes, names, oa, faa25, faa19, cargo):
    """One row per snapshot airport. US codes match OurAirports by IATA code, then by FAA local code."""
    us = oa[oa["iso_country"].isin(US_COUNTRIES)].copy()
    us["state"] = us["iso_region"].str.split("-").str[1].where(us["iso_country"] == "US", us["iso_country"])
    cols = ["name", "municipality", "state", "latitude_deg", "longitude_deg"]
    by_iata = us.dropna(subset=["iata_code"]).drop_duplicates("iata_code").set_index("iata_code")[cols]
    by_local = us.dropna(subset=["local_code"]).drop_duplicates("local_code").set_index("local_code")[cols]
    matched = by_iata.reindex(codes).combine_first(by_local.reindex(codes))

    df = pd.DataFrame(index=pd.Index(codes, name="code"))
    df["name"] = matched["name"].fillna(names.reindex(codes))
    df["city"] = matched["municipality"]
    df["state"] = matched["state"].fillna(faa25["ST"].reindex(codes))
    df["lat"] = matched["latitude_deg"].round(4)
    df["lon"] = matched["longitude_deg"].round(4)
    df["faa_hub"] = faa25["Hub"].reindex(codes)          # L / M / S / N (large, medium, small, nonhub)
    df["faa_enplanements_2025"] = faa25["CY 25 Enplanements"].reindex(codes)
    df["faa_enplanements_2024"] = faa25["CY 24 Enplanements"].reindex(codes)
    df["faa_enplanements_2019"] = faa19["CY 19 Enplanements"].reindex(codes)
    df["faa_enplanements_2018"] = faa19["CY 18 Enplanements"].reindex(codes)
    df["cargo_landed_weight_lbs_2025"] = cargo["2025"].reindex(codes)
    df["cargo_landed_weight_lbs_2024"] = cargo["2024"].reindex(codes)
    counts = [c for c in df.columns if c.startswith(("faa_enplanements", "cargo_landed"))]
    df[counts] = df[counts].round().astype("Int64")      # whole numbers; empty when the FAA has no row
    return df.reset_index()


def read_faa(filename):
    """An FAA Excel file -> table indexed by Locid. Footer rows (totals) have no state and are dropped."""
    df = pd.read_excel(RAW_DIR / filename)
    df.columns = [str(c).strip() for c in df.columns]
    df = df[df["ST"].astype(str).str.strip().str.len() == 2].copy()
    df["Locid"] = df["Locid"].astype(str).str.strip()
    for c in df.columns:
        if "Enplanements" in c or "Landed" in c:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    if "Hub" in df:
        df["Hub"] = df["Hub"].astype(str).str.strip()
    return df.drop_duplicates("Locid").set_index("Locid")


def read_cargo():
    df = read_faa("faa_cy2025_cargo.xlsx")
    return df.rename(columns={c: c[:4] for c in df.columns if "Landed" in c})   # "2025 Landed\nWeight (lbs.)" -> "2025"


def build_international(answers, coords):
    """The 4 measure tables -> one row per year x US airport x foreign airport x carrier."""
    keys = ["year", "usg_apt", "fg_apt", "carrier", "carriergroup"]
    merged = None
    for measure, column in [("departures", "departures"), ("passengers", "passengers"),
                            ("seats", "seats"), ("freight", "freight_lbs")]:
        df = pd.DataFrame(answers[f"intl_{measure}"]).rename(columns={"value": column})
        df[column] = pd.to_numeric(df[column])
        merged = df if merged is None else merged.merge(df, on=keys, how="outer")
    merged = merged.fillna({"departures": 0, "passengers": 0, "seats": 0, "freight_lbs": 0})
    merged["year"] = merged["year"].astype(int)
    merged["carriergroup"] = merged["carriergroup"].astype(int)    # 1 = US carrier, 0 = foreign carrier
    for c in ["departures", "passengers", "seats", "freight_lbs"]:
        merged[c] = merged[c].round().astype("int64")

    def route_miles(row):
        if row.usg_apt in coords.index and row.fg_apt in coords.index:
            a, b = coords.loc[row.usg_apt], coords.loc[row.fg_apt]
            return round(miles(a.latitude_deg, a.longitude_deg, b.latitude_deg, b.longitude_deg))
        return None

    routes = merged[["usg_apt", "fg_apt"]].drop_duplicates()
    routes["distance_mi"] = [route_miles(r) for r in routes.itertuples()]
    merged = merged.merge(routes, on=["usg_apt", "fg_apt"])
    merged["distance_mi"] = merged["distance_mi"].astype("Int64")
    merged = merged.rename(columns={"usg_apt": "us_airport", "fg_apt": "foreign_airport"})
    return merged.sort_values(["year", "us_airport", "foreign_airport", "carrier", "carriergroup"]).reset_index(drop=True)


def build_airfare(rows):
    """Quarterly airport-pair markets -> one row per year x market.
    passengers_per_day is the yearly average: the sum over quarters / 4 (a quarter where the market
    is missing counts as 0). Fares and the large carrier's share are weighted by passengers."""
    df = pd.DataFrame(rows)
    for c in ["year", "quarter", "nsmiles", "passengers", "fare", "large_ms", "fare_low"]:
        df[c] = pd.to_numeric(df[c])
    df["fare_x_pax"] = df["fare"] * df["passengers"]
    df["share_x_pax"] = df["large_ms"] * df["passengers"]
    df["low_x_pax"] = df["fare_low"] * df["passengers"]
    df = df.sort_values(["year", "airport_1", "airport_2", "quarter"])
    g = df.groupby(["year", "airport_1", "airport_2"], as_index=False).agg(
        quarters=("quarter", "count"), nsmiles=("nsmiles", "last"), pax=("passengers", "sum"),
        fare_x_pax=("fare_x_pax", "sum"), share_x_pax=("share_x_pax", "sum"), low_x_pax=("low_x_pax", "sum"),
        carrier_lg=("carrier_lg", "last"))
    out = g[["year", "airport_1", "airport_2", "nsmiles", "quarters"]].copy()
    out["passengers_per_day"] = (g["pax"] / 4).round(1)
    out["fare"] = (g["fare_x_pax"] / g["pax"]).round(2)
    out["large_carrier"] = g["carrier_lg"]
    out["large_carrier_share"] = (g["share_x_pax"] / g["pax"]).round(4)
    out["fare_low"] = (g["low_x_pax"] / g["pax"]).round(2)
    return out


def months_seen(rows, period="month"):
    """[(year, month or quarter), ...] from a 'which months exist' answer."""
    return sorted((int(r["year"]), int(r[period])) for r in rows)


def build(answers, meta):
    """All tables plus the snapshot info. Pure: reads only the answers and data/raw files."""
    traffic, names = build_traffic(answers["traffic"])
    codes = sorted(traffic["code"].unique())
    oa = load_ourairports()
    faa25, faa19, cargo = read_faa("faa_cy2025_cs_enplanements.xlsx"), read_faa("faa_cy2019_cs_enplanements.xlsx"), read_cargo()
    airports = build_airports(codes, names, oa, faa25, faa19, cargo)
    international = build_international(answers, coordinates_by_iata(oa))
    airfare = build_airfare(answers["airfare"])

    intl_months = {m: months_seen(answers[f"intl_{m}_months"]) for m in ("departures", "passengers", "seats", "freight")}
    airfare_quarters = months_seen(answers["airfare_quarters"], "quarter")
    latest_traffic = traffic["month"].max()

    tables = {"airports": airports, "traffic_monthly": traffic,
              "international_routes": international, "airfare_markets": airfare}
    info = {
        "fetched_on": meta["fetched_on"],
        "built_by": "scripts/fetch_data.py",
        "current_year": CURRENT, "base_year": BASE, "years": list(YEARS), "ytd_year": YTD_YEAR,
        "snapshot_floor_passengers": SNAPSHOT_FLOOR,
        "files": {name: {"rows": len(df)} for name, df in tables.items()},
        "sources": {
            "traffic": {"dataset": DATASETS["traffic"], "url": SOCRATA.format(DATASETS["traffic"]),
                        "title": "AFF - T100 Segment Summary By Origin Airport", "latest": latest_traffic,
                        "rows_fetched": len(answers["traffic"]), "used_in": ["traffic_monthly", "airports"]},
            **{f"intl_{m}": {"dataset": DATASETS[f"intl_{m}"], "url": SOCRATA.format(DATASETS[f"intl_{m}"]),
                             "title": f"T-100 international segment, {m}",
                             "latest": "{}-{:02d}".format(*intl_months[m][-1]),
                             "rows_fetched": len(answers[f"intl_{m}"]), "used_in": ["international_routes"]}
               for m in intl_months},
            "airfare": {"dataset": DATASETS["airfare"], "url": SOCRATA.format(DATASETS["airfare"]),
                        "title": "Consumer Airfare Report, Table 1a", "latest": "{}-Q{}".format(*airfare_quarters[-1]),
                        "rows_fetched": len(answers["airfare"]), "used_in": ["airfare_markets"]},
            **{name.rsplit(".", 1)[0]: {"url": url, "used_in": ["airports"],
                                        "latest": "current" if "ourairports" in name else "CY" + name[6:10]}
               for name, url in DOWNLOADS.items()},
        },
        "notes": [
            "Current period is calendar 2025 (decision 9); r495 also has Jan-Aug 2026 for a trend line.",
            "International T-100 counts BOTH directions (to and from the US airport) together.",
            "r495 may leave out some foreign cargo carriers: ANC international departures are lower there "
            "than in the international table.",
            "A carrier-route with zero passengers is treated as a cargo flight (rule of thumb; belly cargo "
            "on passenger flights counts as passenger).",
            "International distance_mi is great-circle, from OurAirports coordinates.",
            "The Consumer Airfare Report covers the contiguous US only (no Alaska or Hawaii), top markets only.",
            "No delay or on-time data could be reached (BTS TranStats is blocked), so there is no congestion data.",
        ],
    }
    check(tables, info, intl_months, airfare_quarters)
    return tables, info


# ---------- 4. Sanity checks: fail loudly ----------

def check(tables, info, intl_months, airfare_quarters):
    """Plain asserts, each with a message. Nothing is written if one fails."""
    airports = tables["airports"].set_index("code")
    traffic = tables["traffic_monthly"]
    intl = tables["international_routes"]
    airfare = tables["airfare_markets"]
    yearly = traffic.groupby(["code", "year"])[["total_passengers", "total_seats", "total_departures"]].sum()
    pax25 = yearly.xs(CURRENT, level="year")["total_passengers"]
    big = pax25[pax25 >= SCOPE_FLOOR].index

    # r495 vs FAA: two independent sources for passengers, should agree closely
    for code in ["BOS", "LAX", "SFO", "SNA", "ANC"]:
        r495, faa = pax25[code], airports.loc[code, "faa_enplanements_2025"]
        assert abs(r495 / faa - 1) <= 0.02, f"{code} 2025 passengers: r495 {r495:,.0f} vs FAA {faa:,.0f} (> 2% apart)"

    # New England, the first example question
    ne = airports[airports["state"].isin(NEW_ENGLAND)]
    assert len(ne) >= 20, f"only {len(ne)} New England airports in the snapshot (expected >= 20)"
    for code in ["BOS", "BDL", "PVD", "MHT", "PWM", "BTV"]:
        assert code in ne.index and pax25.get(code, 0) >= SCOPE_FLOOR, f"{code} missing or below 100k in 2025"

    # Seats can't be fewer than passengers. Strict for airports in scope; a warning for small ones,
    # where charter and cargo quirks are common.
    bad = yearly[yearly["total_seats"] < yearly["total_passengers"]]
    strict = bad[bad.index.get_level_values("code").isin(big)]
    assert strict.empty, f"seats < passengers for airports in scope:\n{strict}"
    if not bad.empty:
        print(f"  warning: {len(bad)} small airport-years have seats < passengers (kept, not in scope)")

    # Every month of the full years, and the latest months not older than seen in the data check
    months = traffic.groupby("year")["month"].nunique()
    for y in YEARS:
        assert months.get(y) == 12, f"r495 has {months.get(y)} months for {y}"
        for m, seen in intl_months.items():
            assert sum(1 for yy, _ in seen if yy == y) == 12, f"international {m} is missing months of {y}"
        assert sum(1 for yy, _ in airfare_quarters if yy == y) == 4, f"airfare is missing quarters of {y}"
    assert info["sources"]["traffic"]["latest"] >= "2026-08", "r495 is older than Aug 2026"
    for m, seen in intl_months.items():
        assert seen[-1] >= (2026, 6), f"international {m} is older than Jun 2026"
    assert airfare_quarters[-1] >= (2026, 1), "airfare is older than 2026 Q1"

    # National total: about 1 billion passengers a year
    us_total = yearly.xs(CURRENT, level="year")["total_passengers"].sum()
    assert 0.9e9 <= us_total <= 1.1e9, f"US 2025 passengers {us_total:,.0f} outside 0.9-1.1 billion"

    # Anchorage long haul, the third example question (data check: 38,809 flights, 99.1% >= 3,000 mi)
    anc = intl[(intl["us_airport"] == "ANC") & (intl["year"] == CURRENT)]
    deps = anc["departures"].sum()
    long_share = anc.loc[anc["distance_mi"] >= LONG_HAUL_MI, "departures"].sum() / deps
    assert deps > 30_000, f"ANC 2025 international flights {deps:,} (expected > 30,000)"
    assert long_share >= 0.90, f"ANC 2025 long-haul share {long_share:.1%} (expected >= 90%)"
    known = intl.loc[intl["distance_mi"].notna(), "departures"].sum() / intl["departures"].sum()
    assert known >= 0.98, f"only {known:.1%} of international flights have a distance (unknown airport codes)"

    # Joins with OurAirports and FAA for the airports in scope
    in_scope = airports.loc[big]
    for col, minimum in [("state", 0.98), ("lat", 0.98), ("faa_hub", 0.95)]:
        share = in_scope[col].notna().mean()
        assert share >= minimum, f"only {share:.1%} of in-scope airports have {col}: " \
                                 f"{list(in_scope.index[in_scope[col].isna()])}"

    # Airfare: about 2,000 markets per year
    per_year = airfare.groupby("year").size()
    for y in YEARS:
        assert per_year.get(y, 0) >= 1_500, f"only {per_year.get(y, 0)} airfare markets in {y}"

    info["checks"] = {
        "us_passengers_2025": int(us_total), "airports_in_snapshot": len(airports),
        "airports_100k_2025": len(big), "new_england_airports": len(ne),
        "anc_2025_international_flights": int(deps), "anc_2025_long_haul_share_of_international": round(float(long_share), 4),
        "international_flights_with_distance": round(float(known), 4),
    }
    print(f"  checks passed: {info['checks']}")


# ---------- 5. Write ----------

def write(tables, info, folder=DATA_DIR):
    folder.mkdir(parents=True, exist_ok=True)
    for name, df in tables.items():
        # "\n" line endings: the same bytes on Windows and Linux, readable diffs
        df.to_csv(folder / f"{name}.csv", index=False, lineterminator="\n")
    sizes = {name: (folder / f"{name}.csv").stat().st_size for name in tables}
    for name, size in sizes.items():
        info["files"][name]["bytes"] = size
    total = sum(sizes.values())
    assert total < 10_000_000, f"snapshot is {total:,} bytes (limit 10 MB)"
    with open(folder / "snapshot_info.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(info, f, indent=2)
        f.write("\n")
    for name, size in sizes.items():
        print(f"  data/{name}.csv: {info['files'][name]['rows']:,} rows, {size / 1e6:.2f} MB")
    print(f"  total {total / 1e6:.2f} MB")


def main():
    parser = argparse.ArgumentParser(description="Build the data snapshot in data/.")
    parser.add_argument("--use-cache", action="store_true",
                        help="rebuild from the answers saved in data/raw/ (no network)")
    args = parser.parse_args()
    print("Fetching" + (" (from cache)" if args.use_cache else ""))
    answers, meta = fetch_all(args.use_cache)
    print("Building and checking")
    tables, info = build(answers, meta)
    print("Writing")
    write(tables, info)


if __name__ == "__main__":
    main()
