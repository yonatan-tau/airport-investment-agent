# tools.py - the tools the agent can use: thin wrappers over airport/scoring.py.
# The model DECIDES which tool to call and with which arguments; this file RUNS it. Every number
# the agent shows comes from here (rule R1): the model never computes anything itself.
#
# Every tool needs three pieces, kept in sync by hand (a test checks it):
#   1. the Python function (what our code runs)
#   2. a schema in TOOL_SCHEMAS (what the model sees - never the code itself)
#   3. an entry in TOOL_FUNCTIONS (tool name -> function)
#
# Every function takes the snapshot `snap` as its FIRST argument. run_tool passes it in; the model
# never sees it. run_tool also rejects unknown arguments and wrong types, and never raises: any
# problem becomes an error result the model can read and explain.

import math

import numpy as np

from airport import data, scoring

DEFAULT_NATIONAL_LIMIT = 10   # a national ranking shows the top 10 unless asked for more
MAX_LIMIT = 50                # never more than this many airports in one result (keeps it readable)
MIN_COMPARE, MAX_COMPARE = 2, 6


def error(message):
    """The one shape of every tool error."""
    return {"status": "error", "message": message}


# ---------- 1. The tools ----------

def rank_airports(snap, region=None, states=None, limit=None):
    """The national ranking, or the national ranking filtered to a region (decision 15).
    A region returns all its in-scope airports unless a limit is given; the US returns the top 10."""
    if region and states:
        return error("Give either region or states, not both.")
    if limit is None and not (region or states):
        limit = DEFAULT_NATIONAL_LIMIT
    if limit is not None:
        limit = min(limit, MAX_LIMIT)
    result = scoring.rank_airports(snap, region=region, states=states, limit=limit)
    if result.get("status") == "ok" and limit is not None and result["ranked_in_region"] > limit:
        result["shown"] = f"top {limit} of {result['ranked_in_region']}"
    return result


def get_airport_score(snap, airport):
    """One airport in full: score, ranks, the 4 parts, traffic and the 2026 trend."""
    return scoring.airport_score(snap, airport)


def compare_airports(snap, airports):
    """2-6 airports side by side, each in full."""
    if not MIN_COMPARE <= len(airports) <= MAX_COMPARE:
        return error(f"Compare needs {MIN_COMPARE} to {MAX_COMPARE} airports; got {len(airports)}. "
                     "For one airport use get_airport_score; for more use rank_airports.")
    return scoring.compare_airports(snap, airports)


def long_haul_share(snap, airport):
    """International long-haul share (3,000+ miles) and a range for the share of all departures."""
    result = scoring.long_haul_share(snap, airport)
    if result.get("status") == "ok":
        # R4: say plainly that this result has no "N of 4", rather than leaving the field out
        result["score_parts"] = "not a score: the Capacity Pressure Score's N of 4 does not apply"
    return result


# ---------- 2. The schemas the model sees ----------
# Plain dicts; llm.make_config turns them into Gemini's format.

AIRPORT_ARG = {"type": "STRING",
               "description": "A 3-letter airport code (e.g. SFO), or 'LA' / 'Santa Ana'. For a city with "
                              "several airports, pass the city name to get suggestions."}

TOOL_SCHEMAS = [
    {
        "name": "rank_airports",
        "description": "Rank airports by Capacity Pressure Score. Scores and national ranks are always "
                       "national (of all in-scope airports); a region or list of states only FILTERS the "
                       "list and adds each airport's rank within it. Each airport comes with its score, "
                       "national rank, regional rank, 'N of 4 parts', CY2025 passengers and all 4 parts. "
                       "Without region or states: the top 10 in the US.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "region": {"type": "STRING", "description": "A built-in region: 'New England'."},
                "states": {"type": "ARRAY", "items": {"type": "STRING"},
                           "description": "Two-letter state codes for any other region, e.g. ['CA', 'OR', 'WA']."},
                "limit": {"type": "INTEGER", "description": f"Optional: how many airports to show (max {MAX_LIMIT})."},
            },
        },
    },
    {
        "name": "get_airport_score",
        "description": "One airport in full: Capacity Pressure Score, national rank, 'N of 4 parts', each "
                       "part's raw value and percentile, passengers 2019/2024/2025, departures, seats, load "
                       "factor, FAA hub class and the Jan-Aug 2026 trend. Returns 'not_found' (with "
                       "suggestions) or 'out_of_scope' (below 100,000 passengers, no score) when relevant.",
        "parameters": {"type": "OBJECT", "properties": {"airport": AIRPORT_ARG}, "required": ["airport"]},
    },
    {
        "name": "compare_airports",
        "description": f"Compare {MIN_COMPARE} to {MAX_COMPARE} airports side by side: for each, everything "
                       "get_airport_score returns, in the order given.",
        "parameters": {
            "type": "OBJECT",
            "properties": {"airports": {"type": "ARRAY", "items": AIRPORT_ARG,
                                        "description": "The airports, e.g. ['LA', 'SNA']."}},
            "required": ["airports"],
        },
    },
    {
        "name": "long_haul_share",
        "description": "Long-haul flights (great-circle distance of 3,000+ statute miles) at one airport, "
                       "CY2025: the share of its international flights (cargo and passenger separately) and "
                       "a RANGE for the share of all its departures. Not part of the score.",
        "parameters": {"type": "OBJECT", "properties": {"airport": AIRPORT_ARG}, "required": ["airport"]},
    },
]

TOOL_FUNCTIONS = {
    "rank_airports": rank_airports,
    "get_airport_score": get_airport_score,
    "compare_airports": compare_airports,
    "long_haul_share": long_haul_share,
}

# The argument names each tool accepts, read from the schemas (so the two cannot drift apart)
ALLOWED_ARGS = {s["name"]: set(s["parameters"].get("properties", {})) for s in TOOL_SCHEMAS}
REQUIRED_ARGS = {s["name"]: set(s["parameters"].get("required", [])) for s in TOOL_SCHEMAS}


# ---------- 3. Running a tool ----------

def run_tool(name, args, snap=None):
    """Runs a tool HERE. Never raises: any problem becomes {"status": "error", "message": ...}.
    `snap` comes from our code (the committed snapshot by default), never from the model."""
    try:
        snap = snap if snap is not None else data.load_snapshot()
        result = clean(_run(name, dict(args or {}), snap))
        if result.get("status") != "error":
            add_context(result, snap)
        table = key_table(name, result)
        if table:
            result["key_table"] = table
        return clean(result)
    except Exception as e:   # a bug or a broken snapshot: tell the model, don't crash the chat
        return error(f"The tool failed ({type(e).__name__}: {e}). Tell the analyst this analysis "
                     "is not available right now; do not guess any numbers.")


def _run(name, args, snap):
    function = TOOL_FUNCTIONS.get(name)
    if function is None:
        return error(f"There is no tool called '{name}'. Tools: {', '.join(TOOL_FUNCTIONS)}.")
    unknown = set(args) - ALLOWED_ARGS[name]
    if unknown:
        return error(f"Unknown argument(s) for {name}: {', '.join(sorted(unknown))}.")
    missing = REQUIRED_ARGS[name] - {k for k, v in args.items() if v not in (None, "", [])}
    if missing:
        return error(f"Missing argument(s) for {name}: {', '.join(sorted(missing))}.")
    problem = check_types(name, args)
    if problem:
        return error(problem)
    return function(snap, **args)


def check_types(name, args):
    """Check (and gently fix) argument types. Returns an error message, or None if all is well.
    Gemini sends whole numbers as floats (10.0), so a whole float is accepted as an int."""
    schema = next(s for s in TOOL_SCHEMAS if s["name"] == name)["parameters"]["properties"]
    for key, value in list(args.items()):
        if value is None:
            continue
        kind = schema[key]["type"]
        if kind == "STRING" and not isinstance(value, str):
            return f"{key} must be text, got {value!r}."
        if kind == "ARRAY":
            if isinstance(value, str) or not all(isinstance(v, str) for v in value):
                return f"{key} must be a list of texts, got {value!r}."
            args[key] = [v for v in value]
        if kind == "INTEGER":
            if isinstance(value, bool) or not isinstance(value, (int, float)) or value != int(value) or value < 1:
                return f"{key} must be a whole number of at least 1, got {value!r}."
            args[key] = int(value)
    return None


def add_context(result, snap):
    """Rule R4: every result says which periods and sources it uses, and how fresh the snapshot is.
    Results from scoring.py already carry periods/sources; not_found results don't, so add them."""
    result.setdefault("periods", scoring.PERIODS)
    result.setdefault("sources", scoring.SOURCES)
    sources = snap.info.get("sources", {})
    result["snapshot"] = {
        "fetched_on": snap.info.get("fetched_on"),
        "latest_data": {label: sources.get(key, {}).get("latest") for label, key in SNAPSHOT_SOURCES.items()},
    }


# The snapshot sources the tools read, by their key in snapshot_info.json
SNAPSHOT_SOURCES = {"traffic": "traffic", "international": "intl_departures", "airfare": "airfare"}


# ---------- 4. The key numbers table (decision 28) ----------
# The model used to leave out numbers its tools returned (2019 passengers, departures...). Now the
# code writes the numbers table and chat.py ALWAYS inserts it after the model's direct answer, so
# which numbers appear, and how they are written, is decided here. Only formatting: no arithmetic.

def fmt_count(x):
    return "n/a" if x is None else f"{x:,}"


def fmt_pct(x):
    return "n/a" if x is None else f"{x:.1f}%"


def fmt_part(part):
    if part["raw_pct"] is None:
        return f"missing: {part.get('missing_because', 'no value')}"
    return f"{fmt_pct(part['raw_pct'])} (percentile {part['percentile']:.1f})"


def fmt_trend(trend):
    if not trend.get("period"):
        return "n/a"
    return (f"passengers {fmt_pct(trend['passengers_change_pct'])} ({fmt_count(trend['passengers_2025'])} "
            f"-> {fmt_count(trend['passengers_2026'])}); departures {fmt_pct(trend['departures_change_pct'])}; "
            f"load factor {fmt_pct(trend['load_factor_2025_pct'])} -> {fmt_pct(trend['load_factor_2026_pct'])}")


def airport_rows(entry):
    """(label, value) rows for one airport result from scoring.airport_score."""
    status = entry.get("status")
    if status == "not_found":
        return [("Capacity Pressure Score", f"not found: '{entry.get('query')}'")]
    t, parts = entry["traffic"], entry.get("parts")
    if status == "ok":
        score = f"{entry['score']:.1f} ({entry['based_on']})"
        rank = f"{entry['national_rank']} of {entry['ranked_airports']}"
    else:   # out_of_scope: below the floor, no score and no rank (R3)
        score = f"no score: below the {scoring.FLOOR:,}-passenger floor"
        rank = "n/a"
    rows = [
        ("Capacity Pressure Score", score),
        ("National rank", rank),
        ("Passengers CY2025", fmt_count(t["passengers_2025"])),
        ("Passengers CY2019", fmt_count(t["passengers_2019"])),
        ("Passengers CY2024", fmt_count(t["passengers_2024"])),
        ("Departures CY2025", fmt_count(t["departures_2025"])),
        ("Departures CY2019", fmt_count(t["departures_2019"])),
        ("Seats CY2025", fmt_count(t["seats_2025"])),
        ("Load factor 2025", fmt_pct(t["load_factor_2025_pct"])),
    ]
    if parts:
        rows += [(parts[p]["name"], fmt_part(parts[p])) for p in scoring.PARTS]
        rows.append(("P4 fare markets 2025", fmt_count(parts["p4"]["fare_markets_2025"])))
    else:
        rows.append(("Passenger growth 2025 vs 2019", fmt_pct(t["passenger_growth_2025_vs_2019_pct"])))
    rows.append((f"{entry['trend_2026'].get('period') or 'Trend 2026'} (not in score)", fmt_trend(entry["trend_2026"])))
    return rows


def markdown_table(header, columns):
    """columns: one list of (label, value) rows per airport, all with the same labels."""
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    labels = []
    for col in columns:   # keep every label, in first-seen order (a not_found column has fewer rows)
        labels += [label for label, _ in col if label not in labels]
    for label in labels:
        cells = [dict(col).get(label, "") for col in columns]
        lines.append("| " + " | ".join([label] + cells) + " |")
    return "\n".join(lines)


def column_name(entry):
    return f"{entry['code']} ({entry['name']})" if entry.get("code") else entry.get("query", "?")


def key_table(name, result):
    """The markdown key numbers table for a result, or None (rank_airports, errors, not_found...)."""
    if result.get("status") != "ok":
        return None
    if name == "get_airport_score":
        return markdown_table(["Metric", column_name(result)], [airport_rows(result)])
    if name == "compare_airports":
        entries = result["airports"]
        return markdown_table(["Metric"] + [column_name(e) for e in entries], [airport_rows(e) for e in entries])
    if name == "long_haul_share":
        r, d = result, result["r495_departures"]
        low, high = r["share_of_all_departures_range_pct"]
        rows = [
            ("Definition", r["definition"]),
            ("Long-haul share of international flights", fmt_pct(r["long_haul_share_of_international_pct"])),
            ("Long-haul flights (international, both directions)", fmt_count(r["long_haul_flights"])),
            ("  of which cargo flights", fmt_count(r["long_haul_cargo_flights"])),
            ("  of which passenger flights", fmt_count(r["long_haul_passenger_flights"])),
            ("International flights (both directions)", fmt_count(r["international_flights"])),
            ("International passengers", fmt_count(r["international_passengers"])),
            ("Long-haul share of all departures (range)", f"{fmt_pct(low)} to {fmt_pct(high)}"),
            ("r495 departures: total / domestic / international",
             f"{fmt_count(d['total'])} / {fmt_count(d['domestic'])} / {fmt_count(d['international'])}"),
        ]
        return markdown_table(["Metric", f"{column_name(r)}, CY{r['year']}"], [rows])
    return None


def clean(value):
    """Make a result safe to send as JSON: NaN -> None, numpy numbers -> plain Python numbers."""
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float) and math.isnan(value):
        return None
    return value


def tool_status(result):
    """One word for a tool's outcome, for the log: ok, not_found, out_of_scope or error."""
    return result.get("status", "ok")
