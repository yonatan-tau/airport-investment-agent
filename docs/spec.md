# Scoring spec: the Capacity Pressure Score

This file defines everything the agent computes, precisely enough to redo by hand from the CSVs in
`data/`. It was written **before** the scoring code; the code must match it, and
`docs/scenarios.md` checks the agent against it.

Decisions behind it: 3 (the score), 7 (scope), 9 (time window), 13–15 (scale, missing parts,
ranking scope) in `docs/decisions.md`.

**Numbers in this file** come from one read-only query on the committed snapshot
(`data/`, fetched 2026-12-10), run on 2026-12-10 while writing this spec, called
**"spec run 2026-12-10"** below.

---

## 1. Scope and periods

| Term | Definition |
|---|---|
| Current year | Calendar 2025 (CY2025), Jan–Dec. |
| Base year | CY2019 (before COVID). |
| Short-term year | CY2024. |
| Latest trend | Jan–Aug 2026 vs Jan–Aug 2025 (section 8). Never part of the score. |
| Passengers, seats, departures of an airport | From `traffic_monthly.csv` (r495, by **origin** airport, so departing passengers), `total_*` columns summed over the 12 months. In code: `Snapshot.yearly`. |
| **In scope** | CY2025 `total_passengers` ≥ **100,000**. 233 airports (spec run 2026-12-10; also `checks.airports_100k_2025` in `snapshot_info.json`). |

Size is a **filter only**: a big airport gets no points for being big, and an airport below the
floor gets no score at all.

## 2. The four parts

All four point the same way: **higher = more capacity pressure** (demand growing or full
relative to the capacity airlines offer).

| Part | Formula | Source (table, columns) | Why it signals pressure |
|---|---|---|---|
| **P1 Passenger growth** | P1 = pax2025 / pax2019 − 1 | `traffic_monthly`: `total_passengers`, years 2019 and 2025 | More travellers than before COVID means more demand on terminals. |
| **P2 Load factor** | P2 = Σ pax2025 / Σ seats2025 (sums over the 12 months, **not** the average of monthly factors) | `traffic_monthly`: `total_passengers`, `total_seats`, 2025 (`yearly.total_load_factor`) | Full planes mean demand is close to the seats offered. |
| **P3 Seat lag** | P3 = (pax2025 / pax2019) / (seats2025 / seats2019) − 1 | `traffic_monthly`: `total_passengers`, `total_seats`, 2019 and 2025 | Passengers growing faster than seats means airlines aren't keeping up. Note: this equals LF2025 / LF2019 − 1 (see Known limitations). |
| **P4 Fare premium vs distance** | see below | `airfare_markets`: `year`, `airport_1`, `airport_2`, `nsmiles`, `fare`, `passengers_per_day`, 2025 | Fares above what the distance predicts suggest demand exceeds supply. |

### P4 in detail

1. Take every 2025 market in `airfare_markets.csv` with `nsmiles` > 0 (2,344 markets, spec run
   2026-12-10). A market is an airport pair; `fare` is the passenger-weighted average one-way fare
   over the year's quarters; `passengers_per_day` is the yearly average.
2. Fit one national line by **weighted least squares**, weights = `passengers_per_day`:
   ln(fare) = a + b · ln(nsmiles).
   Spec run 2026-12-10: **a = 3.3817, b = 0.2977** (so a 1,000-mile market is expected at
   e^(3.3817 + 0.2977·ln 1000) ≈ $230).
3. Market premium = fare / e^(a + b·ln(nsmiles)) − 1.
4. Airport premium **P4** = the average of the market premiums over every market where the
   airport is `airport_1` or `airport_2`, weighted by `passengers_per_day`.
5. P4 exists only if the airport is in **at least 5** such markets in 2025. Fewer markets is too
   thin a sample (HVN has 3, ORH 2, BGR 4). 117 of the 233 in-scope airports have P4 (143 appear
   in at least one market).

The airfare report covers the **contiguous US only** and its top markets, so Alaska and Hawaii
airports (e.g. ANC) never have P4.

### Example raw values (spec run 2026-12-10)

| Airport | Pax 2019 | Pax 2025 | P1 | Seats 2019 | Seats 2025 | P2 | P3 | Fare markets | P4 |
|---|---|---|---|---|---|---|---|---|---|
| BOS | 20,742,138 | 21,143,295 | +1.9% | 25,332,809 | 25,909,334 | 81.6% | −0.3% | 75 | +2.3% |
| BDL | 3,341,910 | 3,289,186 | −1.6% | 4,048,787 | 4,109,725 | 80.0% | −3.0% | 21 | +2.6% |
| SFO | 27,877,799 | 26,493,111 | −5.0% | 33,970,810 | 32,208,823 | 82.3% | +0.2% | 68 | +11.8% |
| LAX | 43,381,770 | 36,790,362 | −15.2% | 51,155,080 | 45,096,924 | 81.6% | −3.8% | 90 | +3.7% |
| SNA | 5,216,290 | 5,532,646 | +6.1% | 6,176,141 | 6,939,970 | 79.7% | −5.6% | 93 | +14.9% |
| HVN | 48,748 | 737,818 | +1,413.5% | 68,503 | 980,397 | 75.3% | +5.8% | 3 | missing |
| ANC | 2,702,811 | 2,714,365 | +0.4% | 3,596,558 | 3,690,505 | 73.5% | −2.1% | 0 | missing |

## 3. One scale: percentile rank (decision 13)

For each part separately, among the in-scope airports **that have that part**:

  percentile = 100 × (rank of the airport's value, lowest = 1, ties get their average rank) / (number of airports ranked)

(in pandas: `100 * series.rank(pct=True)`). So the highest value gets 100 and the lowest gets
100/n (≈ 0.4 for P1 with n = 233). The percentile reads "this airport is at or above X% of
in-scope airports on this part".

By hand: if BDL had the 60th-lowest P1 of 233, its P1 percentile would be 100 × 60/233 = 25.8.

Outliers need no special rule: ILG (+37,762%) and HVN (+1,413%) get P1 percentiles at or near
100, and their size can't push other airports down.

## 4. Missing parts and the final score (decision 14)

  **Capacity Pressure Score = the average of the available part percentiles** (equal weights).

- Every score is reported with **"based on N of 4 parts"**. In practice only P4 can be missing
  (P1–P3 exist for all 233 in-scope airports, since all of them have 2019 data), so N is 3 or 4.
- A missing part is **never** filled in (no neutral 50, no guess).
- The score runs from about 0 to 100. Rank 1 = the highest score. Ties share a rank.

By hand, 4 parts: percentiles 80, 60, 40, 90 → (80 + 60 + 40 + 90) / 4 = 67.5, "based on 4 of 4".
3 parts: 80, 60, 40 → 60.0, "based on 3 of 4 (no airfare data)".

## 5. Ranking scope (decision 15)

- Percentiles and the score are **always national** (all 233 in-scope airports). An airport has
  one score, whatever the question.
- A regional question **filters** the national list. The answer shows the **national rank**
  (of 233) and the **rank within the region**.
- A region is a list of state codes (`airports.state`). Built in: **New England = CT, MA, ME,
  NH, RI, VT** (10 in-scope airports: BOS, BDL, PVD, PWM, HVN, BTV, MHT, BGR, ACK, ORH; MVY,
  with 87,587 CY2025 passengers, is below the floor, decision 19). Any other region is given as
  states.
- Every ranked airport shows its **CY2025 passengers next to its score** (decision 20), so scale
  is visible even though it is not part of the score.

## 6. What a comparison returns

For each airport in the comparison, side by side:

- Capacity Pressure Score, national rank, "based on N of 4 parts";
- each part: raw value **and** percentile (P4 with its number of fare markets);
- passengers 2019 / 2024 / 2025, growth 2025 vs 2019 and 2025 vs 2024;
- departures 2019 / 2025, departures per day 2025 (= departures / 365), seats 2025;
- FAA hub class (`airports.faa_hub`: L/M/S/N);
- the 2026 trend line (section 8);
- the periods and sources used.

## 7. Long-haul share

- **Long haul** = great-circle distance ≥ **3,000 statute miles** (`international_routes.distance_mi`,
  computed from OurAirports coordinates).
- The share is computed from `international_routes.csv`, year 2025, `us_airport` = the airport:
  long-haul share = Σ departures with distance_mi ≥ 3,000 / Σ departures.
  Flights are split into **cargo** (`is_cargo`: a carrier-route with departures and zero
  passengers; a rule of thumb) and **passenger**.
- **This table only covers international flights, counted in both directions** (to and from the
  airport). r495 has no destinations, so domestic flights of 3,000+ mi can't be counted.
- **Share of all departures** is therefore given as a **range**:
  - lower bound = r495 international departures × long-haul share / r495 total departures;
  - upper bound = (international-table flights / 2 × long-haul share) / (r495 domestic departures + international-table flights / 2).
  - The upper bound exists because r495 seems to leave out some foreign cargo carriers (ANC:
    14,067 international departures in r495 vs ≈ 19,400 one way in the international table).
  - Both bounds ignore domestic 3,000+ mi legs, so the true share may be somewhat higher.
- **ANC, 2025 (spec run 2026-12-10):** 38,809 international flights, 38,465 of them long haul =
  **99.1%** (35,104 cargo, 3,361 passenger); only 67,302 international passengers. r495: 88,001
  total departures, 73,934 domestic, 14,067 international. Range: 14,067 × 0.991 / 88,001 =
  **15.8%** to (19,404.5 × 0.991) / (73,934 + 19,404.5) = **20.6%**. The agent says
  "about 16–21% of all departures (international long haul only; domestic 3,000+ mi legs unknown)".

## 8. 2026 trend line

- From `traffic_monthly`, months `2026-01` to `2026-08` (r495's latest is 2026-08) vs the same
  months of 2025: passengers, seats, departures, load factor (sums, as in P2).
- Shown as "latest trend (Jan–Aug 2026 vs Jan–Aug 2025)". **Not** part of the score: it is a
  partial year, and the other sources end earlier (international 2026-06, airfare 2026-Q1).
- Example (spec run 2026-12-10): SFO passengers 17,661,617 → 17,666,721 (0.0%); LAX
  24,787,122 → 23,933,436 (−3.4%); SNA 3,672,399 → 3,644,281 (−0.8%); BDL 2,225,578 →
  2,125,211 (−4.5%).

## 9. What the score is not

- It measures **demand pressure, not congestion**. Congestion needs runway/gate capacity or delay
  data; delay data could not be reached (BTS TranStats is blocked, see `docs/data_check.md`).
- It is not a return on investment: no costs, revenues, gate counts, airport finances or
  construction plans are in the data.
- It is **not a measure of size** (decision 20). A small airport under strong pressure can rank
  above a large one where a smaller pressure applies to far more passengers; the agent shows
  passengers next to every score and says when a large airport may be a bigger absolute
  opportunity.
- "Unmet demand" is not measured directly; P2, P3 and P4 are proxies for it.

## 10. Rules the agent must follow

**HARD** = enforced in code (tests can check them without a model). **SOFT** = in the system
prompt (checked in the evals, by reading the answer).

| # | Rule | Type |
|---|---|---|
| R1 | Scores, percentiles, ranks and shares come only from the scoring code (tools). | HARD |
| R2 | An unknown airport code returns a tool error ("not found", with close matches if any), never invented data. | HARD |
| R3 | An airport below the floor returns "out of scope" with its CY2025 passengers and the floor; no score. Its raw traffic may still be shown. | HARD |
| R4 | Every tool result carries its periods, sources and "N of 4 parts". | HARD |
| R5 | Place names are resolved in code from a fixed list: "LA" / "Los Angeles" → LAX (the result notes BUR, LGB, ONT as other LA-area airports); "Santa Ana" / "Orange County" → SNA. | HARD |
| R6 | Every number in the answer comes from a tool result; nothing from memory. | SOFT |
| R7 | The model does no arithmetic: differences, ratios and averages it needs come from tools. | SOFT |
| R8 | Assumptions used in the answer are stated (time window, scope floor, cargo rule of thumb, what "long haul" means). | SOFT |
| R9 | General knowledge (e.g. SNA's passenger cap, SFO's runways and fog) is labelled "general knowledge, not from our data" and kept apart from data. | SOFT |
| R10 | Questions about congestion are answered as "demand pressure, not congestion", with the reason. | SOFT |
| R11 | Questions the data can't answer (ROI, delays, costs) are declined for that part, with what's missing and what can be offered instead. | SOFT |
| R12 | Requests outside US airport investment analysis are politely declined, restating the scope. | SOFT |

## 11. Known limitations

These are accepted for now and documented; they also go into DESIGN.md.

- **Load factor drives 2 of the 4 parts.** P3 (seat lag) is mathematically the load-factor
  trend: (pax25/pax19) / (seats25/seats19) = LF2025 / LF2019. So P2 (load factor level) and P3
  (load factor change since 2019) both come from the same ratio: load factor carries half of a
  4-part score, and two thirds of a 3-part score (when P4 is missing). They are not the
  same number (a full airport can have a falling load factor, e.g. LAX 84.8% → 81.6%), but they
  are related. Accepted because each answers a different question (level vs trend); revisit if
  rankings look dominated by load factor.
- **P4 covers only half the airports:** 117 of 233 have ≥ 5 fare markets, so about half the
  scores are based on 3 of 4 parts and are not exactly like for like with the others.
- **Island and seasonal fares look like pressure.** ACK (+90.1%, percentile 98.3) and MVY
  (+88.3%, below the floor so not scored) have high premiums from seasonality and short peak
  seasons, not necessarily a lack of capacity. In scoring run 2026-12-10, P4 is what puts ACK
  4th in New England (score 63.1, national rank 65): without P4 its score would be 51.4, 6th in
  New England, behind BOS.
- **Growth vs 2019 rewards new airline bases** from a tiny base (ILG, HVN). Percentiles stop them
  from distorting other airports, but they still rank at the top of P1.
- **Percentiles lose magnitude:** two airports next to each other in rank can be far apart or
  nearly equal in raw value. The raw values are always shown next to the percentiles.
- **No congestion, delay or capacity data**, so the score can't tell whether an airport's
  facilities are actually short of capacity.
- **Cargo rule of thumb:** a carrier-route with zero passengers = cargo. Belly cargo on
  passenger flights counts as passenger.
- **Origin-only traffic:** r495 counts departing passengers and seats. Arrivals are assumed
  symmetric over a year.
- **Airfare covers the top markets of the contiguous US only.**
