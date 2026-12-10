# Data check (2026-12-10, about 1 hour)

Scripts: `scripts/check_socrata.py`, `scripts/socrata_query.py`, `scripts/check_url.py`, `scripts/peek_excel.py`, `scripts/sanity_numbers.py`. Downloads are in `data/raw/` (gitignored).

## Headline

- **BTS TranStats is blocked from this machine.** `transtats.bts.gov` resets every connection, and `bts.gov` answers 403, including with browser-like headers. That means **no domestic T-100 and no On-Time data** here. It looks like an IP/network block, not a scripting problem. **Open question for you:** does https://www.transtats.bts.gov open in your browser? If it does, we can download the files once by hand. If it doesn't, the block covers the whole network.
- **data.transportation.gov (Socrata) works well:** live SoQL queries answer in about 1 s with no key. It has the **international** half of T-100 (monthly, 1990 to **June 2026**) and the DOT Consumer Airfare Report (quarterly, to **2026 Q1**).
- **FAA enplanement files download fine** (CY2025 with CY2024, CY2019 with CY2018, plus all-cargo landed weight).

## Per source

| Source | By script? | Latest | Columns we need | Size |
|---|---|---|---|---|
| T-100 **international** (Socrata `innc-gbgc` departures, `xgub-n9bw` passengers, `bpdu-tujd` seats, `u4sg-r5vg` freight) | **yes, live API** | June 2026 | year, month, usg_apt (US airport), fg_apt (foreign airport), carrier, carriergroup, scheduled/charter/total | about 220–290k rows each since 2019; a one-airport query takes about 1 s |
| T-100 **domestic** segment (TranStats) | **no** (connection reset) | – | – | – |
| BTS On-Time / Airline Delay Cause (TranStats) | **no** (same block) | – | – | – |
| Consumer Airfare Report Table 1a, all US airport-pair markets (Socrata `tfrh-tu9e`) | **yes, live API** | 2026 Q1 | year, quarter, airport_1/2, nsmiles, passengers (per day), fare, carrier_lg/large_ms, carrier_low/fare_low | about 2,100 market rows per quarter; **contiguous US only (no ANC)** |
| FAA commercial-service enplanements (faa.gov xlsx) | **yes** (static files) | CY2025 (file also has CY2024); CY2019 file has CY2018 | Locid, ST, Hub (L/M/S/N), enplanements | about 60 KB per year |
| FAA all-cargo landed weight (faa.gov xlsx) | **yes** | CY2025 | Locid, landed weight 2025/2024 | 29 KB |
| OurAirports airports.csv | **yes** | current | iata_code, iso_region (state), lat/lon | 12.8 MB |
| FAA OPSNET (operations + delays per airport) | **partly**: the page loads, but the data is behind a POST form, not an API | not tried | – | – (I stopped here; it could take more than 20 min) |
| OpenSky API | yes (anonymous call returned 200) | live | – | not useful for yearly statistics; not pursued |

## Sanity numbers

| Number | Result | Expected (from memory) | Looks right? |
|---|---|---|---|
| BOS enplanements CY2025 (FAA) | 21.0M (2019: 20.7M, +1.6%) | about 20–21M | yes |
| SFO enplanements CY2025 | 26.3M (−5.5% vs 2019) | below 2019, still recovering | yes |
| LAX vs SNA enplanements CY2025 | LAX 36.5M (**−15% vs 2019**); SNA 5.5M (+7%) | LAX well below 2019; SNA about 5–6M, close to its passenger cap | yes |
| ANC international flights ≥3,000 mi (2025, via OurAirports distances) | **99.1%** of 38,809 international flights | ANC–Asia legs are about 3,000–5,000 mi | yes, but **international flights only** |
| ANC international passengers 2025 | 67,302 | small; ANC international is almost all cargo | yes, confirms cargo dominates |
| International load factor 2025 (passengers/seats) | SFO 80.7%, LAX 82.1%, BOS 81.7% | about 80–85% | yes |
| SFO international passengers 2025 | 15.4M | about 14–15M (both directions) | yes, so Socrata counts **both directions** together |
| New England list (FAA) | 23 airports: BOS, BDL, PVD, PWM, HVN, BTV, MHT, BGR, … | BOS, BDL, PVD, MHT, PWM, BTV + small fields | yes; **HVN +1,410%** (a new airline base from a tiny 2019 level) shows that growth needs a size floor |
| BOS domestic O&D passengers/day (airfare table) | 2025: 262k summed over 4 quarters (2019: 269k) | – | plausible, but it covers the top markets only, not total traffic |

## What this means for the open decisions

**1. Live API vs snapshot.** Live queries **are possible** (Socrata, about 1 s, no key). FAA data is annual Excel files and can only ever be a snapshot.
**Updated recommendation:** a snapshot built by `scripts/fetch_data.py`, which makes real Socrata API calls and downloads the FAA/OurAirports files. The agent reads the snapshot, so it is fast, works offline, and tests stay stable. Optional stretch: a `--live` flag that runs the same Socrata queries during the chat. "Uses public APIs" is still true and visible in code.

**2. Main dataset.** The planned backbone (domestic T-100 + On-Time) is **not reachable** from here.
**Updated recommendation:** the backbone becomes **FAA enplanements** (all US airports; 2018, 2019, 2024, 2025) plus **Socrata international T-100** (seats, passengers, departures, freight, monthly) plus the **Consumer Airfare Report** (domestic demand, distance, fares, carrier concentration) plus **FAA cargo** and **OurAirports**. We lose domestic seats/flights (so no domestic load factor) and **all delay/taxi data (congestion)**. Fixes, in order of preference:
- a) you download domestic T-100 and Airline Delay Cause once in your browser, if TranStats opens for you (about 15 min);
- b) try the FAA OPSNET form (operations + delays per airport; an unknown amount of time);
- c) no congestion data, and the LAX/SNA question gets answered with demand vs. known constraints, with the gap stated.

**3. KPI and definitions.**
- Composite score, with each part shown separately. Planned parts: (a) growth vs 2019 and vs 2024 (FAA), (b) scale, (c) international load factor (Socrata), (d) fare premium vs distance (airfare table; high fares point to limited supply), (e) congestion, only if a) or b) above works.
- **Size floor needed** (HVN case): ★ at least 100k enplanements, and growth capped or shown as a rank.
- Long haul: ★ ≥3,000 statute miles, great-circle (computed from OurAirports coordinates; Socrata has no distance column). Cargo and passenger flights shown separately.
- **Anchorage caveat:** without domestic T-100 we only have international flights (99% long haul, almost all cargo). ANC's domestic flights (Alaska intrastate, short, and to the lower 48, about 1,400–3,000 mi) are missing, so the "% of all flights" answer **needs domestic T-100** (option a). Otherwise the agent must answer "of international departures" and say so.
- Growth base: ★ CY2025 vs CY2019, with CY2025 vs CY2024 as the short-term trend (all in the FAA files).

**7. Airports in scope.** ★ All FAA commercial-service airports with at least 100k CY2025 enplanements (FAA hub class L/M/S, plus large non-hubs). This keeps New England's BTV, PWM, MHT, BGR, ACK, ORH and drops the tiny fields.

## Alternatives (second check, after TranStats also failed in your browser)

The AFF T-100 datasets are published on **data.bts.gov**, a separate Socrata site that data.transportation.gov mirrors. That is why my first catalog search (limited to data.transportation.gov) missed them. data.bts.gov is reachable even though bts.gov and TranStats are not.

### 1. `r495-tyji` "AFF – T100 Segment Summary By Origin Airport": **yes, the domestic gap is filled**
- **Reachable by live API:** yes, about 2–7 s per query. I saw one transient connection reset; the retry worked.
- **Coverage:** monthly, **Jan 2014 – Aug 2026**, 1,311 origin airports in 2025.
- **Columns:** origin_airport_code/name, year, reporting_month. Then `total_*` and `domestic_*` versions of: departures, passengers, seats, load_factor, passengers_flight, seats_flight, distance_flight (**average** miles per flight, not a total), distance_passenger, payload/freight/mail lbs. International = total − domestic.
- **Not included:** destination airport, carrier, service class (passenger vs cargo).
- **Domestic load factor per airport:** **yes.**

| 2025 | Departures (total) | Passengers (total) | Domestic load factor | vs FAA enplanements CY2025 |
|---|---|---|---|---|
| LAX | 274,058 (2019: 329,493, −17%) | 36.8M | 81.2% | 36.5M, matches |
| SFO | 190,130 (2019: 213,016, −11%) | 26.5M | 83.1% | 26.3M, matches |
| BOS | 191,736 | 21.1M | 81.6% | 21.0M, matches |
| SNA | 51,256 (2019: 47,965, +7%) | 5.53M | 79.8% | 5.52M, matches |
| ANC | 88,001 (domestic 73,934) | 2.71M | 73.7% | 2.73M, matches |

- **ANC by destination or distance:** **not directly.** There is only the average distance per flight (domestic ≈1,350–1,460 mi). Together with the international destination data (Socrata, 99% of international flights ≥3,000 mi):
  - International departures from ANC = 88,001 − 73,934 = **14,067**, so the long-haul share is **at least about 16%** of all ANC departures.
  - Domestic flights of 3,000 mi or more (e.g. ANC–ATL/JFK/MEM cargo legs) can't be counted without destinations, so the true share is somewhat higher.
  - The agent should give "about 16% (lower bound)" and explain why.
  - **Uncertainty:** the Socrata international set has 38,809 ANC flights, both directions and including foreign carriers (≈19.4k one way). r495 shows 14,067 international departures, so r495 may **leave out some foreign cargo carriers**. With the Socrata numbers the share would be closer to 19.4k / (73.9k + 19.4k) ≈ 21%. Reporting a range of about 16–21% is the honest answer.

### 2. ArcGIS FeatureServer `T100_Domestic_Market_and_Segment_Data`: **weak**
- Reachable, but it has **one year only (2024)**, 1,279 airports, and annual totals per origin airport.
- Fields: `year, origin, enplanements, passengers, departures, arrivals, freight, mail`. No seats, so no load factor; no destination; no months.
- r495 is better on every point, so this isn't needed.

### 3. Delay / on-time / delay-cause datasets: **none reachable by API**
- I searched data.transportation.gov, data.bts.gov and the Socrata catalog for delay, on-time, airline delay cause, flight delays and cancellations. Data.gov's API returned 404.
- The only hits on data.bts.gov were **charts** ("U.S. Airport On-Time Performance", "U.S. Airport Delays by Cause", "Major Airport Performance Rankings"). The table behind them (`neuq-kfdt`, Pocket Guide) holds only national or top-5 summaries, up to **2021**. That's not usable.
- **Result: no per-airport delay or taxi-time data can be reached by script.** The remaining option is the FAA OPSNET web form, which I haven't tried.

### Updated recommendation

**2. Main dataset: ★ T-100 AFF by origin airport (`r495-tyji`) as the backbone.**
- It has monthly departures, seats, passengers, load factor, freight and average stage length, domestic and total, from 2014 to Aug 2026, through a live API. Its passenger totals match FAA within about 1%.
- Supporting sources:
  - Socrata international T-100: foreign destinations, for distances.
  - Consumer Airfare Report: fares and the strength of domestic demand.
  - FAA enplanements: hub class and a cross-check.
  - OurAirports: states and coordinates.
- **Congestion:** ★ use a capacity-use proxy and label it as one. The proxy is departures per day plus load factor plus seats-per-departure trend. Add a note that we have no delay data and why. Try OPSNET only as a stretch (more than 20 min, uncertain).

**3. KPI and definitions:**
- ★ **Capacity Pressure Score**, built from four parts, each shown separately:
  - (a) passenger growth, latest 12 months vs 2019 (r495, monthly, so a rolling 12-month window up to Aug 2026 is possible);
  - (b) load factor (total);
  - (c) seat growth lagging passenger growth (demand rising faster than airlines add capacity);
  - (d) average fare premium, where the airfare data covers the airport.
- Scale enters as a filter, not as a score part.
- Weights in one config, explained in the design doc.
- **Congestion (LAX vs SNA)** is answered by a separate comparison, not the score: departures/day, passengers/day, load factor, change vs 2019. SNA's flight/passenger caps (general knowledge, labelled as such) explain why its load is policy-limited.
- **Long haul:** ★ ≥3,000 statute miles. For ANC it is reported as a range (about 16–21%) with the reason, and cargo is noted as dominant (freight lbs + about 67k international passengers).

**7. Airports in scope:** ★ unchanged. At least 100k passengers in the latest 12 months, computed from r495 so everything uses one source. FAA hub class is added as a label.

## Next, before deciding

- ~~Check TranStats in your browser~~: done. It doesn't open there either, so the manual-download option is gone. See "Alternatives" above.
- Open decisions 1, 2, 3, 7 can now be decided. Recommendations are in "Alternatives" (decision 1 stays as above: a snapshot built by API calls).
