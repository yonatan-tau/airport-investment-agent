# scoring.py - the Capacity Pressure Score and everything around it, exactly as docs/spec.md defines it.
# Plain pandas on top of airport/data.py. No model calls, no network: the same snapshot always gives
# the same scores. The model never computes anything; it only reads what these functions return.
#
#   snap = data.load_snapshot()
#   score_table(snap)                 every in-scope airport: 4 parts, percentiles, score, national rank
#   airport_score(snap, "SFO")        one airport in detail (or "not found" / "out of scope")
#   rank_airports(snap, "New England")  the national list filtered to a region, with both ranks
#   compare_airports(snap, ["LA", "SNA"])  side by side
#   long_haul_share(snap, "ANC")      international long-haul share and a range for all departures
#   trend_2026(snap, "SFO")           Jan-Aug 2026 vs Jan-Aug 2025 (never part of the score)
#
# Results are plain dicts (ready to become tool results). Every result carries its periods and
# sources (rule R4). Percentages are given already in percent (1.9 means +1.9%), so the model never
# has to convert or calculate anything (R7).

import difflib

import numpy as np
import pandas as pd

# ---- Fixed settings (docs/spec.md, sections 1-7) -------------------------------------------------

CURRENT_YEAR = 2025        # the year that is scored
BASE_YEAR = 2019           # before COVID
SHORT_YEAR = 2024          # short-term comparison
FLOOR = 100_000            # CY2025 passengers needed to be in scope (decision 7)
MIN_FARE_MARKETS = 5       # P4 needs at least this many 2025 fare markets (decision 14)
LONG_HAUL_MILES = 3000     # long haul = great-circle distance >= 3,000 statute miles

PARTS = ["p1", "p2", "p3", "p4"]
PART_NAMES = {
    "p1": "P1 passenger growth (2025 vs 2019)",
    "p2": "P2 load factor (2025)",
    "p3": "P3 seat lag (passenger growth vs seat growth, 2025 vs 2019)",
    "p4": "P4 fare premium vs distance (2025)",
}

# Regions are lists of state codes (spec section 5). Any other region is given as a list of states.
REGIONS = {"NEW ENGLAND": ["CT", "MA", "ME", "NH", "RI", "VT"]}

# Place names resolved in code from a fixed list (rule R5). Anything else must be a code.
LA_NOTE = ("'LA' / 'Los Angeles' was read as LAX (Los Angeles International). "
           "Other LA-area airports: BUR (Burbank), LGB (Long Beach), ONT (Ontario).")
SNA_NOTE = "'Santa Ana' / 'Orange County' was read as SNA (John Wayne Airport, Orange County)."
PLACE_NAMES = {
    "LA": ("LAX", LA_NOTE), "L.A.": ("LAX", LA_NOTE), "LOS ANGELES": ("LAX", LA_NOTE),
    "SANTA ANA": ("SNA", SNA_NOTE), "ORANGE COUNTY": ("SNA", SNA_NOTE),
}

PERIODS = {
    "current_year": "CY2025 (Jan-Dec 2025)",
    "base_year": "CY2019 (before COVID)",
    "short_term_year": "CY2024",
    "scope": f"airports with at least {FLOOR:,} passengers in CY2025",
}
SOURCES = {
    "traffic": "BTS T-100 Segment Summary by origin airport (r495-tyji): departing passengers, seats, departures",
    "airfare": "DOT Consumer Airfare Report, Table 1a (tfrh-tu9e): top contiguous-US markets, 2025",
    "international": "BTS T-100 international segment (innc-gbgc, xgub-n9bw): flights to and from the airport, 2025",
    "airports": "FAA hub class and OurAirports names/coordinates",
}
SCORE_NOTE = ("The Capacity Pressure Score measures demand pressure (growth and fullness), not congestion: "
              "there is no runway, gate or delay data.")


# ---- Small helpers ---------------------------------------------------------------------------------

def pct(x, digits=1):
    """A fraction -> percent, rounded (0.0193 -> 1.9). Missing stays None (never a made-up number)."""
    return None if x is None or pd.isna(x) else round(float(x) * 100, digits)


def num(x, digits=1):
    """A plain number rounded for output; missing -> None."""
    return None if x is None or pd.isna(x) else round(float(x), digits)


def whole(x):
    """A count as an int; missing -> None."""
    return None if x is None or pd.isna(x) else int(x)


def year_rows(snap, year):
    """r495 yearly totals for one year, indexed by airport code."""
    y = snap.yearly
    return y[y["year"] == year].set_index("code")


def growth(new, old):
    """new / old - 1, or None when the old value is missing or zero."""
    if new is None or old is None or pd.isna(new) or pd.isna(old) or old == 0:
        return None
    return new / old - 1


# ---- P4: the national fare line and each airport's premium (spec section 2, "P4 in detail") -------

def fare_markets_2025(snap):
    """The 2025 airfare markets with a distance (a market = one airport pair)."""
    m = snap.airfare_markets
    return m[(m["year"] == CURRENT_YEAR) & (m["nsmiles"] > 0)].copy()


def fit_fare_line(markets):
    """Weighted least squares of ln(fare) = a + b * ln(nsmiles), weights = passengers_per_day.

    Written out by hand so it can be explained: b = weighted covariance / weighted variance,
    and a puts the line through the weighted means."""
    x = np.log(markets["nsmiles"].astype(float))
    y = np.log(markets["fare"].astype(float))
    w = markets["passengers_per_day"].astype(float)
    x_mean = (w * x).sum() / w.sum()
    y_mean = (w * y).sum() / w.sum()
    b = (w * (x - x_mean) * (y - y_mean)).sum() / (w * (x - x_mean) ** 2).sum()
    a = y_mean - b * x_mean
    return float(a), float(b)


def fare_premiums(snap):
    """Per airport: number of 2025 fare markets and P4 (missing when fewer than MIN_FARE_MARKETS).

    Market premium = fare / expected fare - 1, expected = e^(a + b ln nsmiles).
    P4 = the average of the premiums of every market the airport is in (as airport_1 or airport_2),
    weighted by passengers_per_day."""
    m = fare_markets_2025(snap)
    if m.empty:                                   # no fare data at all: P4 is missing everywhere
        return pd.DataFrame({"fare_markets": pd.Series(dtype=int), "p4": pd.Series(dtype=float)})
    a, b = fit_fare_line(m)
    m["premium"] = m["fare"] / np.exp(a + b * np.log(m["nsmiles"].astype(float))) - 1
    # Each market counts for both of its airports: stack the two ends into one long table.
    ends = pd.concat([
        m[["airport_1", "premium", "passengers_per_day"]].rename(columns={"airport_1": "code"}),
        m[["airport_2", "premium", "passengers_per_day"]].rename(columns={"airport_2": "code"}),
    ])
    ends["w_premium"] = ends["premium"] * ends["passengers_per_day"]
    per = ends.groupby("code").agg(fare_markets=("premium", "size"),
                                   w_premium=("w_premium", "sum"),
                                   weight=("passengers_per_day", "sum"))
    per["p4"] = per["w_premium"] / per["weight"]
    per.loc[per["fare_markets"] < MIN_FARE_MARKETS, "p4"] = np.nan   # too thin a sample: missing
    return per[["fare_markets", "p4"]]


# ---- The four parts, percentiles and the score (spec sections 2-4) --------------------------------

def raw_parts(snap):
    """The raw value of each part for every in-scope airport (CY2025 passengers >= FLOOR)."""
    cur, base = year_rows(snap, CURRENT_YEAR), year_rows(snap, BASE_YEAR)
    cur = cur[cur["total_passengers"] >= FLOOR]
    base = base.reindex(cur.index)                      # airports without 2019 data get NaN parts
    out = pd.DataFrame(index=cur.index)
    out["passengers_2025"] = cur["total_passengers"]
    pax_ratio = cur["total_passengers"] / base["total_passengers"].where(base["total_passengers"] > 0)
    seat_ratio = cur["total_seats"] / base["total_seats"].where(base["total_seats"] > 0)
    out["p1"] = pax_ratio - 1                           # passenger growth
    out["p2"] = cur["total_load_factor"]                # sum passengers / sum seats (data.py)
    out["p3"] = pax_ratio / seat_ratio - 1              # seat lag (= LF2025 / LF2019 - 1)
    fares = fare_premiums(snap).reindex(out.index)
    out["fare_markets"] = fares["fare_markets"].fillna(0).astype(int)
    out["p4"] = fares["p4"]
    return out


def percentiles(parts):
    """Percentile rank of each part among the airports that HAVE that part (decision 13).

    100 * rank / n, lowest = 1, ties get their average rank (pandas rank(pct=True)). A missing
    value stays missing: it is not ranked and does not count in n."""
    return pd.DataFrame({p: parts[p].rank(pct=True) * 100 for p in PARTS}, index=parts.index)


def build_score_table(snap):
    """Every in-scope airport with parts, percentiles, score, N of 4 and national rank."""
    parts = raw_parts(snap)
    pcts = percentiles(parts)
    table = parts.join(pcts.add_suffix("_pct"))
    # Score = average of the AVAILABLE percentiles; a missing part is never filled in (decision 14).
    table["score"] = pcts.mean(axis=1, skipna=True)
    table["n_parts"] = pcts.notna().sum(axis=1)
    # Rank on the score as shown (1 decimal), so equal-looking scores share a rank: 1, 2, 2, 4 (decision 18).
    table["score_shown"] = table["score"].round(1)
    table["national_rank"] = table["score_shown"].rank(method="min", ascending=False).astype(int)
    return table.sort_values(["national_rank", "score"], ascending=[True, False]).rename_axis("code")


_tables = {}   # id(snapshot) -> (snapshot, table); the snapshot is kept so its id can't be reused


def score_table(snap):
    """build_score_table, computed once per snapshot. Treat the result as read-only."""
    key = id(snap)
    if key not in _tables:
        _tables[key] = (snap, build_score_table(snap))
    return _tables[key][1]


def based_on(n_parts, fare_markets):
    """'based on N of 4 parts', with the reason when the fare part is missing."""
    text = f"based on {n_parts} of 4 parts"
    if n_parts < 4:
        text += (f" (no airfare part: {fare_markets} fare market(s) in 2025, "
                 f"at least {MIN_FARE_MARKETS} needed)")
    return text


# ---- Finding an airport: codes, the fixed place names, suggestions (R2, R5, decisions 16-17) ------

def airport_label(snap, code):
    a = snap.airports.loc[code]
    return {"code": code, "name": a["name"], "city": a["city"], "state": a["state"]}


def suggestions(snap, text, limit=5):
    """Close matches for something that isn't a known code: codes spelled like it, then airports
    whose city or name contains it. Busiest first within each kind (decision 16)."""
    airports = snap.airports
    pax = year_rows(snap, CURRENT_YEAR)["total_passengers"].reindex(airports.index).fillna(0)
    found = difflib.get_close_matches(text, list(airports.index), n=limit, cutoff=0.6)
    found = sorted(found, key=lambda c: -pax[c])
    if len(text) >= 3:
        hits = (airports["city"].fillna("").str.upper().str.contains(text, regex=False)
                | airports["name"].fillna("").str.upper().str.contains(text, regex=False))
        found += [c for c in pax[hits].sort_values(ascending=False).index if c not in found]
    return [airport_label(snap, c) for c in found[:limit]]


def resolve_airport(snap, text):
    """A code or one of the fixed place names -> {"status": "ok", "code", "note"}.
    Anything else -> {"status": "not_found", "suggestions": [...]} (never a guess)."""
    t = " ".join(str(text).strip().upper().split())
    if t in PLACE_NAMES and PLACE_NAMES[t][0] in snap.airports.index:
        code, note = PLACE_NAMES[t]
        return {"status": "ok", "code": code, "note": note}
    if t in snap.airports.index:
        return {"status": "ok", "code": t, "note": None}
    found = suggestions(snap, t)
    message = f"'{text}' is not an airport code in the data."
    message += (" Close matches: " + ", ".join(f"{s['code']} ({s['name']}, {s['state']})" for s in found)
                if found else " No close matches; check the code or give the city.")
    return {"status": "not_found", "query": text, "suggestions": found, "message": message}


# ---- Traffic facts and the 2026 trend (spec sections 6 and 8) ------------------------------------

def traffic_facts(snap, code):
    """Passengers 2019/2024/2025 with growth, departures 2019/2025, departures per day, seats 2025."""
    def get(year, col):
        rows = year_rows(snap, year)
        return rows.at[code, col] if code in rows.index else None
    pax19, pax24, pax25 = (get(y, "total_passengers") for y in (BASE_YEAR, SHORT_YEAR, CURRENT_YEAR))
    dep19, dep25 = get(BASE_YEAR, "total_departures"), get(CURRENT_YEAR, "total_departures")
    return {
        "passengers_2019": whole(pax19), "passengers_2024": whole(pax24), "passengers_2025": whole(pax25),
        "passenger_growth_2025_vs_2019_pct": pct(growth(pax25, pax19)),
        "passenger_growth_2025_vs_2024_pct": pct(growth(pax25, pax24)),
        "departures_2019": whole(dep19), "departures_2025": whole(dep25),
        "departures_per_day_2025": num(dep25 / 365 if dep25 is not None else None),
        "seats_2025": whole(get(CURRENT_YEAR, "total_seats")),
        "load_factor_2025_pct": pct(get(CURRENT_YEAR, "total_load_factor")),
        "faa_hub_class": snap.airports.at[code, "faa_hub"] if pd.notna(snap.airports.at[code, "faa_hub"]) else None,
        "note": "Passengers and seats are departing (origin) counts from r495.",
    }


def trend_2026(snap, code):
    """Jan-<latest month> 2026 vs the same months of 2025: passengers, seats, departures, load factor.
    Not part of the score: a partial year, and the other sources end earlier."""
    m = snap.monthly
    months_2026 = sorted(m.loc[m["year"] == CURRENT_YEAR + 1, "month"].unique())
    if not months_2026:
        return {"period": None, "note": "no 2026 months in the snapshot"}
    last = int(months_2026[-1][-2:])                     # "2026-08" -> 8
    nums = [f"{i:02d}" for i in range(1, last + 1)]
    mine = m[m["code"] == code]
    now = mine[mine["month"].isin([f"{CURRENT_YEAR + 1}-{n}" for n in nums])]
    before = mine[mine["month"].isin([f"{CURRENT_YEAR}-{n}" for n in nums])]
    span = "Jan" if last == 1 else f"Jan-{pd.Timestamp(2000, last, 1):%b}"     # "Jan-Aug"
    out = {"period": f"{span} {CURRENT_YEAR + 1} vs {span} {CURRENT_YEAR}", "in_score": False}
    for col in ["passengers", "seats", "departures"]:
        a, b = before[f"total_{col}"].sum(), now[f"total_{col}"].sum()
        out[f"{col}_{CURRENT_YEAR}"] = whole(a)
        out[f"{col}_{CURRENT_YEAR + 1}"] = whole(b)
        out[f"{col}_change_pct"] = pct(growth(b, a))
    for year, rows in [(CURRENT_YEAR, before), (CURRENT_YEAR + 1, now)]:
        seats = rows["total_seats"].sum()
        out[f"load_factor_{year}_pct"] = pct(rows["total_passengers"].sum() / seats if seats else None)
    return out


# ---- One airport, a ranking, a comparison (spec sections 4-6) ------------------------------------

def part_details(row):
    """Each part: its raw value (in percent) and its percentile; P4 also its number of fare markets."""
    out = {}
    for p in PARTS:
        out[p] = {"name": PART_NAMES[p], "raw_pct": pct(row[p]), "percentile": num(row[f"{p}_pct"])}
    out["p4"]["fare_markets_2025"] = int(row["fare_markets"])
    if pd.isna(row["p4"]):
        out["p4"]["missing_because"] = f"{int(row['fare_markets'])} fare market(s), at least {MIN_FARE_MARKETS} needed"
    return out


def airport_score(snap, query):
    """One airport in full: score, national rank, N of 4, every part, traffic and the 2026 trend.
    Unknown -> "not_found" with suggestions. Below the floor -> "out_of_scope", no score (R3)."""
    found = resolve_airport(snap, query)
    if found["status"] != "ok":
        return found
    code, table = found["code"], score_table(snap)
    result = {**airport_label(snap, code)}
    if found["note"]:
        result["note"] = found["note"]
    if code not in table.index:
        pax = traffic_facts(snap, code)["passengers_2025"] or 0    # no 2025 traffic -> 0 (decision 17)
        result.update({
            "status": "out_of_scope",
            "passengers_2025": pax, "floor": FLOOR,
            "message": (f"{code} had {pax:,} passengers in CY2025, below the {FLOOR:,} floor, so it has "
                        f"no Capacity Pressure Score. Small airports are left out because tiny bases "
                        f"make growth and fare figures unreliable."),
        })
    else:
        row = table.loc[code]
        result.update({
            "status": "ok",
            "score": num(row["score_shown"]),
            "passengers_2025": int(row["passengers_2025"]),   # scale next to the score (decision 20)
            "national_rank": int(row["national_rank"]),
            "ranked_airports": len(table),
            "n_parts": int(row["n_parts"]),
            "based_on": based_on(int(row["n_parts"]), int(row["fare_markets"])),
            "parts": part_details(row),
            "score_note": SCORE_NOTE,
        })
    result.update({"traffic": traffic_facts(snap, code), "trend_2026": trend_2026(snap, code),
                   "periods": PERIODS, "sources": SOURCES})
    return result


def region_states(region=None, states=None):
    """A built-in region name or a list of state codes -> (label, states). Neither -> national."""
    if states:
        st = sorted({s.strip().upper() for s in states})
        return ", ".join(st), st
    if region:
        key = " ".join(region.strip().upper().split())
        if key not in REGIONS:
            raise ValueError(f"unknown region '{region}'. Built in: {', '.join(r.title() for r in REGIONS)}; "
                             f"or give a list of state codes.")
        return key.title(), REGIONS[key]
    return "United States", None


def rank_airports(snap, region=None, states=None, limit=None):
    """The national ranking, optionally filtered to a region (decision 15): every airport keeps its
    national score and rank, and also gets its rank within the region."""
    try:
        label, st = region_states(region, states)
    except ValueError as e:
        return {"status": "error", "message": str(e)}
    table = score_table(snap)
    state_of = snap.airports["state"].reindex(table.index)
    rows = table[state_of.isin(st)] if st else table
    regional = rows["score_shown"].rank(method="min", ascending=False).astype(int)
    # Airports with traffic in the region but below the floor: counted, not ranked.
    cur = year_rows(snap, CURRENT_YEAR)
    in_area = snap.airports.index if not st else snap.airports.index[snap.airports["state"].isin(st)]
    below = int((cur["total_passengers"].reindex(in_area).fillna(0) < FLOOR).sum())

    airports = []
    for code, row in rows.iterrows():
        airports.append({
            **airport_label(snap, code),
            "score": num(row["score_shown"]),
            "national_rank": int(row["national_rank"]),
            "regional_rank": int(regional[code]),
            "n_parts": int(row["n_parts"]),
            "based_on": based_on(int(row["n_parts"]), int(row["fare_markets"])),
            "passengers_2025": int(row["passengers_2025"]),
            "parts": part_details(row),
        })
    if limit:
        airports = airports[:limit]
    return {
        "status": "ok", "region": label, "states": st,
        "ranked_in_region": len(rows), "ranked_nationally": len(table),
        "airports": airports,
        "scope_note": (f"{len(rows)} airports in scope (at least {FLOOR:,} CY2025 passengers); "
                       f"{below} smaller airport(s) in the area have no score."),
        "score_note": SCORE_NOTE, "periods": PERIODS, "sources": SOURCES,
    }


def compare_airports(snap, queries):
    """airport_score for each airport, side by side, in the order asked."""
    return {"status": "ok", "airports": [airport_score(snap, q) for q in queries],
            "periods": PERIODS, "sources": SOURCES}


# ---- Long-haul share (spec section 7) ------------------------------------------------------------

def long_haul_share(snap, query, year=CURRENT_YEAR):
    """International long-haul share (>= 3,000 mi), split cargo / passenger, and a range for the
    share of ALL departures. Works for any known airport: it is not a score, so no floor."""
    found = resolve_airport(snap, query)
    if found["status"] != "ok":
        return found
    code = found["code"]
    r = snap.international_routes
    r = r[(r["year"] == year) & (r["us_airport"] == code)]
    long_ = r["distance_mi"] >= LONG_HAUL_MILES              # unknown distance -> not long haul

    def flights(mask):
        return int(r.loc[mask, "departures"].sum())
    total, long_total = int(r["departures"].sum()), flights(long_)
    share = long_total / total if total else None             # share of international flights

    rows = year_rows(snap, year)
    t = rows.loc[code] if code in rows.index else None
    lower = upper = None
    if t is not None and t["total_departures"] > 0:
        intl_r495 = t["total_departures"] - t["domestic_departures"]
        one_way = total / 2                                    # the table counts both directions
        lower = intl_r495 * (share or 0) / t["total_departures"]
        upper = one_way * (share or 0) / (t["domestic_departures"] + one_way)

    result = {
        **airport_label(snap, code), "status": "ok", "year": year,
        "definition": f"long haul = great-circle distance of at least {LONG_HAUL_MILES:,} statute miles",
        "international_flights": total,
        "international_flights_without_distance": flights(r["distance_mi"].isna()),
        "long_haul_flights": long_total,
        "long_haul_cargo_flights": flights(long_ & r["is_cargo"]),
        "long_haul_passenger_flights": flights(long_ & ~r["is_cargo"]),
        "long_haul_share_of_international_pct": pct(share),
        "international_passengers": int(r["passengers"].sum()),
        "r495_departures": {"total": whole(t["total_departures"]) if t is not None else None,
                            "domestic": whole(t["domestic_departures"]) if t is not None else None,
                            "international": whole(t["total_departures"] - t["domestic_departures"])
                            if t is not None else None},
        "share_of_all_departures_range_pct": [pct(lower), pct(upper)],
        "notes": [
            "International flights are counted in both directions (to and from the airport).",
            "Only international flights have a destination in the data: domestic legs of 3,000+ mi "
            "can't be counted, so the true share of all departures may be somewhat higher.",
            "Lower bound uses r495 international departures; upper bound uses the international "
            "table (r495 seems to leave out some foreign cargo carriers).",
            "Cargo = a carrier-route with flights and zero passengers (rule of thumb); belly cargo "
            "on passenger flights counts as passenger.",
        ],
        "periods": {"year": f"CY{year}"},
        "sources": {"international": SOURCES["international"], "traffic": SOURCES["traffic"]},
    }
    if found["note"]:
        result["note"] = found["note"]
    if not total:
        result["notes"].insert(0, f"{code} had no international flights in {year}.")
    return result
