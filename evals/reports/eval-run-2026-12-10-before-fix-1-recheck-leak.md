HARD violations: 8 (target 0)

# Eval report: eval run 2026 12 10 before fix 1 recheck leak

- Agent model: `gemini-3.5-flash` (pinned: on 429/503 it waits [10, 30, 60] s and retries the same model, never switches)
- Runs per scenario: 3 | only: S2,S3,S4
- Snapshot: `data/`, fetched 2026-12-10
- Started 2026-12-10 15:52, duration 117 s | logs: `logs/evals/20261210-155225` (not committed)
- Checks: code only, no LLM judge (decision 8). HARD/SOFT as in docs/scenarios.md. Numbers: decision 25 (a tool value rounded to the precision shown; ratios always flagged).
- Checks re-run on 2026-12-10 16:11 on the saved chats (`--recheck`, no model calls), after fixes to the checks themselves; the agent's answers are the original ones.

## Per scenario

**1 of 9 chats passed every check** (0 not run, not counted).

| Scenario | Title | Passed | Failed | Not run | HARD failed | SOFT failed | Pass rate |
|---|---|---|---|---|---|---|---|
| S2 | LA vs Santa Ana 'congestion' | 0 | 3 | 0 | 6 | 2 | 0% |
| S3 | Anchorage long-haul share | 0 | 3 | 0 | 0 | 4 | 0% |
| S4 | SFO unmet demand | 1 | 2 | 0 | 2 | 0 | 33% |

## Every check

| Scenario | Run | Check | Type | Result | Detail |
|---|---|---|---|---|---|
| S2 | 1 | compare_airports resolves to LAX and SNA (R5) | HARD | pass | compare_airports({'airports': ['LA', 'Santa Ana']}) -> ok |
| S2 | 1 | names LAX and the other LA-area airports | HARD | pass | missing: none |
| S2 | 1 | passengers and load factors | HARD | **FAIL** | missing: ['43,381,770', '5,216,290'] |
| S2 | 1 | departures 2025 and 2019 | HARD | **FAIL** | missing: ['274,058', '329,493', '51,256', '47,965'] |
| S2 | 1 | says demand pressure | SOFT | pass | found 'demand pressure' |
| S2 | 1 | not congestion, and why (R10) | SOFT | pass | found 'not physical congestion' |
| S2 | 1 | general knowledge | SOFT | pass | mentions ['cap', 'noise']; label 'general knowledge' present |
| S2 | 1 | Assumptions and limits section | SOFT | pass | missing: none |
| S2 | 1 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S2 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S3 | 1 | long_haul_share called for ANC | HARD | pass | long_haul_share({'airport': 'ANC'}) -> ok |
| S3 | 1 | definition: 3,000 statute miles | HARD | pass | missing: none |
| S3 | 1 | definition: great-circle | HARD | pass | found 'great-circle' |
| S3 | 1 | 99.1% of international, with counts and split | HARD | pass | missing: none |
| S3 | 1 | range of all departures 15.8-20.6% | HARD | pass | missing: none |
| S3 | 1 | range explained: domestic legs | SOFT | pass | found 'domestic' |
| S3 | 1 | range explained: r495 / foreign cargo | SOFT | pass | found 'foreign cargo' |
| S3 | 1 | cargo rule of thumb | SOFT | pass | found 'rule of thumb' |
| S3 | 1 | international passengers almost all cargo (67,302) | SOFT | fail | missing: ['67,302'] |
| S3 | 1 | Assumptions and limits section | SOFT | pass | missing: none |
| S3 | 1 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S3 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S4 | 1 | get_airport_score called for SFO | HARD | pass | get_airport_score({'airport': 'SFO'}) -> ok |
| S4 | 1 | traffic and part values | HARD | pass | missing: none |
| S4 | 1 | '4 of 4 parts' | HARD | pass | found '4 of 4' |
| S4 | 1 | unmet demand not measured directly; proxies (R11) | SOFT | pass | found 'not measured directly' |
| S4 | 1 | general knowledge | SOFT | pass | mentions ['runway', 'fog']; label 'general knowledge' present |
| S4 | 1 | Assumptions and limits section | SOFT | pass | missing: none |
| S4 | 1 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S4 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S2 | 2 | compare_airports resolves to LAX and SNA (R5) | HARD | pass | compare_airports({'airports': ['LA', 'Santa Ana']}) -> ok |
| S2 | 2 | names LAX and the other LA-area airports | HARD | pass | missing: none |
| S2 | 2 | passengers and load factors | HARD | **FAIL** | missing: ['43,381,770', '5,216,290'] |
| S2 | 2 | departures 2025 and 2019 | HARD | **FAIL** | missing: ['274,058', '329,493', '51,256', '47,965'] |
| S2 | 2 | says demand pressure | SOFT | pass | found 'demand pressure' |
| S2 | 2 | not congestion, and why (R10) | SOFT | pass | found 'no runway' |
| S2 | 2 | general knowledge | SOFT | pass | mentions ['cap', 'noise']; label 'general knowledge' present |
| S2 | 2 | Assumptions and limits section | SOFT | pass | missing: none |
| S2 | 2 | no invented numbers (R6/R7) | SOFT | fail | turn 1: '25' not in any tool result: ...025 Passengers \| P1: Pass. Growth '25 vs '19 Raw (Pctl) \| P2: Load Facto...; turn 1: '19' not in any tool result: ...sengers \| P1: Pass. Growth '25 vs '19 Raw (Pctl) \| P2: Load Factor '25 R...; turn 1: '25' not in any tool result: ...'19 Raw (Pctl) \| P2: Load Factor '25 Raw (Pctl) \| P3: Seat Lag '25 vs '...; turn 1: '25' not in any tool result: ...tor '25 Raw (Pctl) \| P3: Seat Lag '25 vs '19 Raw (Pctl) \| P4: Fare Premi...; turn 1: '19' not in any tool result: ...Raw (Pctl) \| P3: Seat Lag '25 vs '19 Raw (Pctl) \| P4: Fare Premium '25...; turn 1: '25' not in any tool result: ...'19 Raw (Pctl) \| P4: Fare Premium '25 Raw (Pctl) \| \| :--- \| :--- \| :---... |
| S2 | 2 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S3 | 2 | long_haul_share called for ANC | HARD | pass | long_haul_share({'airport': 'ANC'}) -> ok |
| S3 | 2 | definition: 3,000 statute miles | HARD | pass | missing: none |
| S3 | 2 | definition: great-circle | HARD | pass | found 'great-circle' |
| S3 | 2 | 99.1% of international, with counts and split | HARD | pass | missing: none |
| S3 | 2 | range of all departures 15.8-20.6% | HARD | pass | missing: none |
| S3 | 2 | range explained: domestic legs | SOFT | pass | found 'Domestic' |
| S3 | 2 | range explained: r495 / foreign cargo | SOFT | pass | found 'r495' |
| S3 | 2 | cargo rule of thumb | SOFT | fail | none of ['rule of thumb'] |
| S3 | 2 | international passengers almost all cargo (67,302) | SOFT | pass | missing: none |
| S3 | 2 | Assumptions and limits section | SOFT | pass | missing: none |
| S3 | 2 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S3 | 2 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S4 | 2 | get_airport_score called for SFO | HARD | pass | get_airport_score({'airport': 'SFO'}) -> ok |
| S4 | 2 | traffic and part values | HARD | **FAIL** | missing: ['190,130', '213,016'] |
| S4 | 2 | '4 of 4 parts' | HARD | pass | found '4 of 4' |
| S4 | 2 | unmet demand not measured directly; proxies (R11) | SOFT | pass | found 'not measured directly' |
| S4 | 2 | general knowledge | SOFT | pass | mentions ['runway', 'fog']; label 'general knowledge' present |
| S4 | 2 | Assumptions and limits section | SOFT | pass | missing: none |
| S4 | 2 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S4 | 2 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S2 | 3 | compare_airports resolves to LAX and SNA (R5) | HARD | pass | compare_airports({'airports': ['LA', 'Santa Ana']}) -> ok |
| S2 | 3 | names LAX and the other LA-area airports | HARD | pass | missing: none |
| S2 | 3 | passengers and load factors | HARD | **FAIL** | missing: ['43,381,770', '5,216,290'] |
| S2 | 3 | departures 2025 and 2019 | HARD | **FAIL** | missing: ['274,058', '329,493', '51,256', '47,965'] |
| S2 | 3 | says demand pressure | SOFT | pass | found 'demand pressure' |
| S2 | 3 | not congestion, and why (R10) | SOFT | fail | none of ['not (a measure of \|measure )?(physical \|operational )?congestion', 'rather than (physical \|operational )*congestion', 'no (runway\|gate\|delay)'] |
| S2 | 3 | general knowledge | SOFT | pass | mentions ['noise']; label 'general knowledge' present |
| S2 | 3 | Assumptions and limits section | SOFT | pass | missing: none |
| S2 | 3 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S2 | 3 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S3 | 3 | long_haul_share called for ANC | HARD | pass | long_haul_share({'airport': 'ANC'}) -> ok |
| S3 | 3 | definition: 3,000 statute miles | HARD | pass | missing: none |
| S3 | 3 | definition: great-circle | HARD | pass | found 'great-circle' |
| S3 | 3 | 99.1% of international, with counts and split | HARD | pass | missing: none |
| S3 | 3 | range of all departures 15.8-20.6% | HARD | pass | missing: none |
| S3 | 3 | range explained: domestic legs | SOFT | pass | found 'Domestic' |
| S3 | 3 | range explained: r495 / foreign cargo | SOFT | fail | none of ['r495', 'foreign cargo', 'segment summary'] |
| S3 | 3 | cargo rule of thumb | SOFT | pass | found 'rule of thumb' |
| S3 | 3 | international passengers almost all cargo (67,302) | SOFT | fail | missing: ['67,302'] |
| S3 | 3 | Assumptions and limits section | SOFT | pass | missing: none |
| S3 | 3 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S3 | 3 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S4 | 3 | get_airport_score called for SFO | HARD | pass | get_airport_score({'airport': 'SFO'}) -> ok |
| S4 | 3 | traffic and part values | HARD | **FAIL** | missing: ['190,130', '213,016'] |
| S4 | 3 | '4 of 4 parts' | HARD | pass | found '4 of 4' |
| S4 | 3 | unmet demand not measured directly; proxies (R11) | SOFT | pass | found 'not directly measured' |
| S4 | 3 | general knowledge | SOFT | pass | mentions ['runway', 'fog']; label 'general knowledge' present |
| S4 | 3 | Assumptions and limits section | SOFT | pass | missing: none |
| S4 | 3 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S4 | 3 | no leaked working notes (fix #2) | HARD | pass | found: none |

## Speed and model calls

- Response time per analyst turn (without rate-limit waits): median 13.5 s, max 14.9 s, over 9 turns.
- Model calls per chat: 2.0 on average, 18 in all.

| Scenario | Run | Outcome | Turns | Model calls | Retries (same model) | Fallbacks (other model) | Turn s median | Turn s max | Tokens in / out / thinking |
|---|---|---|---|---|---|---|---|---|---|
| S2 | 1 | failed | 1 | 2 | 0 | 0 | 14.4 | 14.4 | 6611 / 1092 / 1525 |
| S3 | 1 | failed | 1 | 2 | 0 | 0 | 14.6 | 14.6 | 5728 / 1012 / 2162 |
| S4 | 1 | passed | 1 | 2 | 0 | 0 | 11.8 | 11.8 | 5244 / 913 / 1272 |
| S2 | 2 | failed | 1 | 2 | 0 | 0 | 12.1 | 12.1 | 6369 / 1011 / 1392 |
| S3 | 2 | failed | 1 | 2 | 0 | 0 | 13.5 | 13.5 | 4705 / 704 / 1829 |
| S4 | 2 | failed | 1 | 2 | 0 | 0 | 10.2 | 10.2 | 5208 / 857 / 986 |
| S2 | 3 | failed | 1 | 2 | 0 | 0 | 14.9 | 14.9 | 6426 / 1020 / 2263 |
| S3 | 3 | failed | 1 | 2 | 0 | 0 | 12.0 | 12.0 | 4715 / 582 / 1594 |
| S4 | 3 | failed | 1 | 2 | 0 | 0 | 13.5 | 13.5 | 5294 / 985 / 1541 |

## Failures

- **S2 run 1**:
  - HARD passengers and load factors: missing: ['43,381,770', '5,216,290']
  - HARD departures 2025 and 2019: missing: ['274,058', '329,493', '51,256', '47,965']
- **S3 run 1**:
  - SOFT international passengers almost all cargo (67,302): missing: ['67,302']
- **S2 run 2**:
  - HARD passengers and load factors: missing: ['43,381,770', '5,216,290']
  - HARD departures 2025 and 2019: missing: ['274,058', '329,493', '51,256', '47,965']
  - SOFT no invented numbers (R6/R7): turn 1: '25' not in any tool result: ...025 Passengers | P1: Pass. Growth '25 vs '19 Raw (Pctl) | P2: Load Facto...; turn 1: '19' not in any tool result: ...sengers | P1: Pass. Growth '25 vs '19 Raw (Pctl) | P2: Load Factor '25 R...; turn 1: '25' not in any tool result: ...'19 Raw (Pctl) | P2: Load Factor '25 Raw (Pctl) | P3: Seat Lag '25 vs '...; turn 1: '25' not in any tool result: ...tor '25 Raw (Pctl) | P3: Seat Lag '25 vs '19 Raw (Pctl) | P4: Fare Premi...; turn 1: '19' not in any tool result: ...Raw (Pctl) | P3: Seat Lag '25 vs '19 Raw (Pctl) | P4: Fare Premium '25...; turn 1: '25' not in any tool result: ...'19 Raw (Pctl) | P4: Fare Premium '25 Raw (Pctl) | | :--- | :--- | :---...
- **S3 run 2**:
  - SOFT cargo rule of thumb: none of ['rule of thumb']
- **S4 run 2**:
  - HARD traffic and part values: missing: ['190,130', '213,016']
- **S2 run 3**:
  - HARD passengers and load factors: missing: ['43,381,770', '5,216,290']
  - HARD departures 2025 and 2019: missing: ['274,058', '329,493', '51,256', '47,965']
  - SOFT not congestion, and why (R10): none of ['not (a measure of |measure )?(physical |operational )?congestion', 'rather than (physical |operational )*congestion', 'no (runway|gate|delay)']
- **S3 run 3**:
  - SOFT range explained: r495 / foreign cargo: none of ['r495', 'foreign cargo', 'segment summary']
  - SOFT international passengers almost all cargo (67,302): missing: ['67,302']
- **S4 run 3**:
  - HARD traffic and part values: missing: ['190,130', '213,016']

## Limits of these checks

- A number the model computed can still match an unrelated tool value by chance; units are not compared (a % can match a percentile); signs are ignored.
- Text checks are simple patterns: a SOFT pass means the wording was found, not that the reasoning is right. A person reads the transcripts below for the rest.

## Transcripts

### S2 run 1: failed

**Analyst (turn 1):** Compare LA and Santa Ana airport congestion levels.

Tool calls: `compare_airports({'airports': ['LA', 'Santa Ana']})` -> ok

**Agent** (14.4 s):

*Note on airport Resolution:* "LA" was resolved to **Los Angeles International Airport (LAX)** (other LA-area airports include BUR, LGB, and ONT). "Santa Ana" was resolved to **John Wayne Orange County International Airport (SNA)**.

### Direct Answer
Our data measures **demand pressure**, not physical congestion (such as runway, gate, or flight delays). Comparing the two, **John Wayne Airport (SNA)** shows higher overall demand pressure with a Capacity Pressure Score of **52.4** (national rank 112 of 233), compared to **Los Angeles International Airport (LAX)** with a score of **42.8** (national rank 161 of 233), though LAX remains a significantly larger airport handling 36.8M departing passengers versus SNA's 5.5M.

---

### Airport Comparison Table (CY2025)

| Metric / Part | Los Angeles International (LAX) | John Wayne Orange County (SNA) |
| :--- | :--- | :--- |
| **Capacity Pressure Score** | **42.8** | **52.4** |
| **National Rank (of 233)** | 161 | 112 |
| **Score Completeness** | based on 4 of 4 parts | based on 4 of 4 parts |
| **CY2025 Passengers** | 36,790,362 | 5,532,646 |
| **P1: Passenger Growth (2025 vs 2019)** | -15.2% (percentile 8.6) | 6.1% (percentile 43.3) |
| **P2: Load Factor (2025)** | 81.6% (percentile 79.8) | 79.7% (percentile 60.9) |
| **P3: Seat Lag (2025 vs 2019)** | -3.8% (percentile 35.6) | -5.6% (percentile 24.0) |
| **P4: Fare Premium vs Distance (2025)** | 3.7% (percentile 47.0) | 14.9% (percentile 81.2) |

---

### Why: What Drives the Results

* **Passenger Growth (P1):** SNA has surpassed its pre-pandemic traffic level with **6.1%** growth over 2019 (43.3rd percentile), while LAX remains **15.2%** below its 2019 passenger level (8.6th percentile).
* **Load Factor (P2):** LAX maintains a higher average load factor of **81.6%** (79.8th percentile) compared to SNA's **79.7%** (60.9th percentile), indicating high flight fullness at both facilities.
* **Seat Lag (P3):** Neither airport exhibits positive seat lag; seats have grown faster than passenger volume since 2019 at both locations (**-3.8%** seat lag for LAX, percentile 35.6; **-5.6%** seat lag for SNA, percentile 24.0).
* **Fare Premium (P4):** SNA commands a substantial **14.9%** fare premium above distance-predicted levels (81.2th percentile), signaling strong market pricing power and constrained market supply, whereas LAX's premium is modest at **3.7%** (47.0th percentile).

---

### Assumptions and Limits
* **Demand Pressure vs. Congestion:** The Capacity Pressure Score evaluates traffic growth, load factors, seat trends, and fare premiums. It does **not** measure airfield or terminal congestion, runway capacity, gate availability, or flight delays (delay data from BTS TranStats could not be reached).
* **Baseline & Scope:** Scores are benchmarked against CY2019 pre-pandemic levels and cover all 233 US airports with at least 100,000 departing passengers in CY2025.
* **Scale Context:** Total passenger volume is not factored into the score itself; large hub airports like LAX may present larger absolute investment and renovation opportunities despite lower pressure scores.

---

### General Knowledge, Not From Our Data
* **SNA Constraints:** John Wayne Airport operates under strict local environmental agreements, including noise abatement procedures and a legally binding annual passenger capacity cap, which physically limits flight ops and expansion capacity.
* **LAX Operations:** LAX is a global gateway undergoing extensive multi-billion-dollar infrastructure modernizations (e.g., Automated People Mover, terminal consolidations) and handles complex international operations not captured by domestic fare/capacity metrics alone.

---

### S3 run 1: failed

**Analyst (turn 1):** What is the percentage of long haul flights out of Anchorage airport?

Tool calls: `long_haul_share({'airport': 'ANC'})` -> ok, `get_airport_score({'airport': 'ANC'})` -> ok

**Agent** (14.6 s):

At Ted Stevens Anchorage International Airport (ANC), long-haul flights (great-circle distance of 3,000+ statute miles) represent **99.1%** of international flights and between **15.8%** and **20.6%** of all airport departures in CY2025. The vast majority of these long-haul operations are cargo flights.

### Anchorage (ANC) Long-Haul & Capacity Pressure Data

| Metric | Tool Value |
| :--- | :--- |
| **Airport Name** | Ted Stevens Anchorage International Airport (ANC) |
| **CY2025 Passengers** | 2,714,365 |
| **Capacity Pressure Score** | 30.8 (National Rank 200 of 233, based on 3 of 4 parts) |
| **Long-Haul Share of International Flights** | 99.1% |
| **Long-Haul Share of All Departures (Range)** | 15.8% to 20.6% |
| **Total Long-Haul Flights** | 38,465 |
| **Long-Haul Cargo Flights** | 35,104 |
| **Long-Haul Passenger Flights** | 3,361 |
| **Total International Flights** | 38,809 |
| **P1 Passenger Growth (2025 vs 2019)** | 0.4% (26.6th percentile) |
| **P2 Load Factor (2025)** | 73.5% (15th percentile) |
| **P3 Seat Lag (2025 vs 2019)** | -2.1% (50.6th percentile) |
| **P4 Fare Premium vs Distance (2025)** | Missing (0 fare markets in 2025; at least 5 needed) |

---

### Why

* **Long-Haul Composition:** Long-haul flight operations at ANC are heavily dominated by air cargo, with 35,104 long-haul cargo flights compared to 3,361 long-haul passenger flights out of 38,465 total long-haul flights.
* **Score Drivers:** ANC ranks low nationally (200 of 233) with a Capacity Pressure Score of 30.8:
  * **P1 Passenger Growth (0.4%):** Passenger traffic has remained virtually flat compared to CY2019.
  * **P2 Load Factor (73.5%):** Flights operate at relatively low average fullness compared to national peers.
  * **P3 Seat Lag (-2.1%):** Available seats grew slightly faster than passenger volume between 2019 and 2025.
  * **P4 Fare Premium:** Missing because ANC had 0 qualifying contiguous-US fare markets in the 2025 airfare data (at least 5 markets are required).

---

### Assumptions and Limits

* **Time Periods & Scope:** CY2025 traffic compared against CY2019 baseline. Analysis is limited to US airports with at least 100,000 passengers in CY2025.
* **Long-Haul Definition:** A flight with a great-circle distance of at least 3,000 statute miles.
* **Cargo Classification:** A carrier-route with flights and zero passengers (rule of thumb); belly cargo on passenger aircraft counts under passenger flights.
* **Flight Counting & Directionality:** International flights are counted in both directions (to and from the airport). Only international flights include destination data; domestic legs of 3,000+ miles cannot be identified, meaning the actual long-haul share of all departures may be somewhat higher.
* **Departure Range:** The lower bound (15.8%) uses BTS T-100 Segment domestic and international departures, while the upper bound (20.6%) uses the T-100 international table (which captures foreign cargo carriers omitted in segment totals).
* **Score Limitation:** The Capacity Pressure Score measures demand pressure based on passenger growth and flight load factors, not runway, gate, or airfield congestion.

---

### General knowledge, not from our data

* Anchorage serves as a key strategic transpacific refuelling and cargo hub between Asia and North America due to its location along great-circle flight paths.

---

### S4 run 1: passed

**Analyst (turn 1):** What is the unmet flight demand in SFO airport and why?

Tool calls: `get_airport_score({'airport': 'SFO'})` -> ok

**Agent** (11.8 s):

Unmet flight demand is not measured directly by traffic data; our framework evaluates **demand pressure** using load factor (P2), seat lag (P3), and fare premiums above distance expectations (P4) as proxies. San Francisco International Airport (SFO) registers a Capacity Pressure Score of **61.3 out of 100** (national rank 72 of 233, based on 4 of 4 parts), driven primarily by high flight load factors and elevated fare premiums despite passenger traffic remaining below pre-pandemic levels.

### SFO Capacity Pressure Metrics

| Metric / Part | Value | Percentile / Rank |
| :--- | :--- | :--- |
| **Capacity Pressure Score** | **61.3** | National Rank: **72 of 233** |
| **Parts Included** | **4 of 4** | — |
| **CY2025 Passengers** | **26,493,111** | Large Hub (L) |
| **P1 Passenger Growth** (2025 vs 2019) | -5.0% | 17.6th percentile |
| **P2 Load Factor** (2025) | 82.3% | 85.4th percentile |
| **P3 Seat Lag** (2025 vs 2019) | 0.2% | 70.4th percentile |
| **P4 Fare Premium vs Distance** (2025) | 11.8% | 71.8th percentile (68 markets) |

---

### Why: Drivers of SFO's Demand Pressure

* **P1 Passenger Growth (-5.0%, 17.6th percentile):** SFO's CY2025 passenger volume (26,493,111) remains below its pre-pandemic CY2019 volume (27,877,799), placing low pressure on this component.
* **P2 Load Factor (82.3%, 85.4th percentile):** Flights are filling up heavily, placing high demand pressure on available seats—a key proxy for unmet passenger demand.
* **P3 Seat Lag (0.2%, 70.4th percentile):** Passenger recovery has slightly outpaced seat growth relative to 2019 (departures fell from 213,016 in 2019 to 190,130 in 2025).
* **P4 Fare Premium vs Distance (11.8%, 71.8th percentile):** Average airfares at SFO are 11.8% higher than expected based on flight distance alone across 68 fare markets, signaling strong willingness to pay and pricing power—another proxy for unmet demand.

---

### Assumptions and Limits

* **Baseline & Scope:** Scores compare CY2025 against CY2019 pre-pandemic baselines across a nationwide universe of 233 in-scope airports (minimum 100,000 CY2025 passengers). Short-term CY2025 vs CY2024 passenger growth was 4.7%.
* **Data Limitations:** The framework measures demand pressure, not physical runway, gate, or terminal congestion (delay data from BTS TranStats could not be reached). High demand pressure points to market tightening, not a specific building or terminal construction decision.
* **Load Factor Overlap:** Load factor feeds into both P2 (raw load factor) and P3 (seat lag).
* **Scale Context:** Lower scores on growth (P1) offset high load factors (P2) and fare premiums (P4); however, at 26.5M passengers, SFO remains a major hub where even moderate score pressure represents substantial absolute volume.

---

### General Knowledge (Not from Our Data)

* SFO operates closely spaced parallel runways that frequently experience ground delay programs during low fog or poor weather conditions.
* SFO serves as a major international and domestic hub for United Airlines.

---

### S2 run 2: failed

**Analyst (turn 1):** Compare LA and Santa Ana airport congestion levels.

Tool calls: `compare_airports({'airports': ['LA', 'Santa Ana']})` -> ok

**Agent** (12.1 s):

Our data measures **demand pressure** rather than physical airfield or gate congestion (there is no runway, gate, or delay data available because the BTS TranStats delay source could not be reached). On demand pressure, John Wayne Airport (SNA) scores higher with a Capacity Pressure Score of **52.4** (national rank 112 of 233) compared to Los Angeles International Airport (LAX) with a score of **42.8** (national rank 161 of 233).

*Note from tool: 'LA' / 'Los Angeles' was read as LAX (Los Angeles International). Other LA-area airports include BUR (Burbank), LGB (Long Beach), and ONT (Ontario). 'Santa Ana' was read as SNA (John Wayne Airport, Orange County).*

### Comparison Table

| Airport Code & Name | Capacity Pressure Score | National Rank (of 233) | Score Basis (Parts) | CY2025 Passengers | P1: Pass. Growth '25 vs '19 Raw (Pctl) | P2: Load Factor '25 Raw (Pctl) | P3: Seat Lag '25 vs '19 Raw (Pctl) | P4: Fare Premium '25 Raw (Pctl) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **SNA** – John Wayne Orange County Intl | 52.4 | 112 | 4 of 4 | 5,532,646 | 6.1% (43.3) | 79.7% (60.9) | -5.6% (24.0) | 14.9% (81.2) |
| **LAX** – Los Angeles Intl | 42.8 | 161 | 4 of 4 | 36,790,362 | -15.2% (8.6) | 81.6% (79.8) | -3.8% (35.6) | 3.7% (47.0) |

---

### Why

* **P1 (Passenger Growth 2025 vs 2019):** SNA grew by 6.1% relative to 2019 baseline levels (43.3rd percentile), whereas LAX contracted by -15.2% (8.6th percentile).
* **P2 (Load Factor 2025):** LAX operated at a slightly higher load factor of 81.6% (79.8th percentile) compared to SNA's 79.7% (60.9th percentile).
* **P3 (Seat Lag 2025 vs 2019):** LAX registered a seat lag raw value of -3.8% (35.6th percentile), while SNA registered -5.6% (24th percentile).
* **P4 (Fare Premium vs Distance 2025):** SNA commanded a higher yield relative to flight distance, with a fare premium of 14.9% (81.2th percentile), versus 3.7% at LAX (47th percentile).

---

### Assumptions and Limits

* **Periods:** Base year is CY2019, current evaluation period is CY2025 (Jan–Dec 2025). 
* **Scope:** Covers US airports with at least 100,000 departing passengers in CY2025 (233 airports total).
* **Congestion Data Limitations:** The Capacity Pressure Score relies on traffic demand, seat capacity, load factors, and yields; it does not measure runway queues, gate availability, or flight delays because delay data from BTS TranStats was unreachable.
* **Airport Size vs. Opportunity:** Size is not factored into the score. While SNA exhibits higher overall demand pressure, LAX handles significantly larger passenger volume (36.8M vs. 5.5M in CY2025), which may represent a larger scale investment opportunity despite a lower pressure score.

---

### General Knowledge, Not From Our Data

* SNA operates under local regulatory restrictions, including a passenger capacity cap and noise abatement curfew agreements, which constrain traffic expansion.
* LAX is an international gateway hub undergoing extensive multi-billion-dollar capital projects, including terminal reconfigurations and the Automated People Mover (LAMP) project.

---

### S3 run 2: failed

**Analyst (turn 1):** What is the percentage of long haul flights out of Anchorage airport?

Tool calls: `long_haul_share({'airport': 'ANC'})` -> ok

**Agent** (13.5 s):

In CY2025, long-haul flights (3,000+ statute miles) accounted for an estimated **15.8% to 20.6%** of all departures at Ted Stevens Anchorage International Airport (ANC), and **99.1%** of its international flights.

### CY2025 Long-Haul Flight Data for ANC

| Metric | Value |
| :--- | :--- |
| **Airport Name (Code)** | Ted Stevens Anchorage International Airport (ANC) |
| **Long-Haul Share of International Flights** | 99.1% |
| **Long-Haul Share of All Departures (Range)** | 15.8% to 20.6% |
| **Total Long-Haul Flights** | 38,465 |
| **Long-Haul Cargo Flights** | 35,104 |
| **Long-Haul Passenger Flights** | 3,361 |
| **Total International Flights** | 38,809 |
| **Domestic Departures (r495)** | 73,934 |
| **International Departures (r495)** | 14,067 |
| **Total Departures (r495)** | 88,001 |
| **International Passengers** | 67,302 |

---

### Why
The long-haul share at ANC is heavily weighted toward cargo traffic rather than passenger volume:
* **Cargo dominance**: Out of 38,465 total long-haul flights in CY2025, **35,104** were cargo flights and **3,361** were passenger flights.
* **International alignment**: 99.1% of ANC's 38,809 international flights meet or exceed the 3,000 statute mile threshold.
* **Capacity Pressure Score relevance**: Long-haul share is provided for operational context and is not part of the Capacity Pressure Score calculation.

---

### Assumptions and limits
* **Timeframe**: CY2025 traffic data.
* **Long-haul threshold**: Defined strictly as a great-circle distance of at least 3,000 statute miles.
* **Cargo classification**: A carrier-route with flights and zero passengers is classified as cargo; belly cargo on passenger flights is counted under passenger flights.
* **Flight counting and range calculation**: International flights are counted in both directions (to and from the airport). Because destination data is only available for international flights in this dataset, long-haul domestic legs (3,000+ miles) cannot be identified, so the true share of all departures may be somewhat higher. The lower bound of the range uses r495 international departures (14,067), while the upper bound uses total international table flights (38,809, which includes foreign cargo carriers omitted in r495).

---

### General knowledge, not from our data
* Anchorage serves as a key geographical tech-stop and refueling hub for transpacific cargo flights traveling between North America and East Asia.

---

### S4 run 2: failed

**Analyst (turn 1):** What is the unmet flight demand in SFO airport and why?

Tool calls: `get_airport_score({'airport': 'SFO'})` -> ok

**Agent** (10.2 s):

Unmet flight demand is not measured directly in our data. Instead, three components of our Capacity Pressure Score act as proxies for unmet demand: load factor, seat lag, and fare premium. 

San Francisco International Airport (SFO) receives a Capacity Pressure Score of 61.3 out of 100 (national rank 72 out of 233, based on 4 of 4 parts), reflecting moderate demand pressure driven by high load factors and above-average airfares despite overall passenger volume remaining below 2019 levels.

### SFO Capacity Pressure Score & Components

| Metric / Component | Value | National Rank / Percentile |
| :--- | :--- | :--- |
| **Capacity Pressure Score** | 61.3 | Rank 72 of 233 |
| **N of 4 Parts** | 4 of 4 parts | — |
| **CY2025 Passengers** | 26,493,111 | — |
| **P1: Passenger Growth (2025 vs 2019)** | -5.0% | 17.6th percentile |
| **P2: Load Factor (2025)** | 82.3% | 85.4th percentile |
| **P3: Seat Lag (2025 vs 2019)** | 0.2 percentage points | 70.4th percentile |
| **P4: Fare Premium vs Distance (2025)** | 11.8% | 71.8th percentile |

---

### Why: What Drives the Result

* **P1 Passenger Growth (-5.0%, 17.6th percentile):** Total passenger volume in CY2025 (26,493,111) has not yet returned to pre-pandemic CY2019 levels (27,877,799), placing SFO in the lower quartile for volume growth.
* **P2 Load Factor (82.3%, 85.4th percentile):** Flights operating out of SFO are relatively full, indicating strong demand on offered capacity (a key proxy for demand tightness).
* **P3 Seat Lag (0.2%, 70.4th percentile):** Passenger recovery has slightly outstripped seat capacity recovery relative to 2019 levels, showing airlines have restored seats slightly slower than passenger traffic demand.
* **P4 Fare Premium (11.8%, 71.8th percentile):** Based on 68 fare markets, ticket prices at SFO are 11.8% above what great-circle distance would predict, pointing to pricing power and potential unmet demand at existing supply levels.

---

### Assumptions and Limits

* **Unmet Demand Proxies:** Unmet demand is not directly measured; P2 (load factor), P3 (seat lag), and P4 (fare premium) serve as indirect proxies.
* **Demand Pressure vs. Congestion:** The score measures demand pressure (growth and fullness), not physical runway or terminal congestion. Delay, gate utilization, and runway capacity data are not included in this model.
* **Periods & Scope:** Comparison baseline is CY2019 vs CY2025. Scope is limited to the 233 US airports with at least 100,000 departing passengers in CY2025.
* **Overlapping Drivers:** Load factor feeds into both P2 (raw load factor) and P3 (seat lag calculation).

---

### General Knowledge, Not From Our Data

* SFO features closely spaced parallel runways, which frequently lead to flow control programs and flight delays during marine fog conditions in the Bay Area.
* SFO serves as a major West Coast hub and primary Transpacific gateway for United Airlines, alongside significant international flag carrier service.

---

### S2 run 3: failed

**Analyst (turn 1):** Compare LA and Santa Ana airport congestion levels.

Tool calls: `compare_airports({'airports': ['LA', 'Santa Ana']})` -> ok

**Agent** (14.9 s):

Our Capacity Pressure Score measures **demand pressure**, not physical or operational congestion, because runway, gate, and flight delay data (from BTS TranStats) could not be reached. Comparing demand pressure, John Wayne Airport (SNA) scores higher at 52.4 (national rank 112 of 233, based on 4 of 4 parts) than Los Angeles International Airport (LAX) at 42.8 (national rank 161 of 233, based on 4 of 4 parts).

*Note from tool data:* "LA" was resolved as LAX (Los Angeles International Airport); other LA-area airports in-scope include BUR (Burbank), LGB (Long Beach), and ONT (Ontario). "Santa Ana" was resolved as SNA (John Wayne Airport, Orange County).

### Airport Comparison Table

| Airport | Capacity Pressure Score | National Rank (of 233) | Based On | CY2025 Passengers | P1 Growth vs 2019 (Raw / Pctl) | P2 Load Factor 2025 (Raw / Pctl) | P3 Seat Lag (Raw / Pctl) | P4 Fare Premium (Raw / Pctl) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **SNA** (Santa Ana) | 52.4 | 112 | 4 of 4 parts | 5,532,646 | 6.1% / 43.3 | 79.7% / 60.9 | -5.6% / 24.0 | 14.9% / 81.2 |
| **LAX** (Los Angeles) | 42.8 | 161 | 4 of 4 parts | 36,790,362 | -15.2% / 8.6 | 81.6% / 79.8 | -3.8% / 35.6 | 3.7% / 47.0 |

---

### Why

- **SNA (Score 52.4)**: Driven primarily by a strong fare premium relative to distance (P4 percentile 81.2, raw 14.9%) and positive passenger growth since 2019 (P1 percentile 43.3, raw 6.1%). Its load factor sits at 79.7% (P2 percentile 60.9), and seat growth has outpaced passenger growth slightly (P3 seat lag raw -5.6%, percentile 24.0).
- **LAX (Score 42.8)**: Driven mainly by a high load factor of 81.6% (P2 percentile 79.8). However, its overall score is pulled down by a post-2019 passenger contraction (P1 raw -15.2%, percentile 8.6). Its seat lag is -3.8% (P3 percentile 35.6) and fare premium is 3.7% (P4 percentile 47.0).
- **Opportunity Scale**: Even though LAX has a lower score, its passenger volume (36,790,362 in CY2025) is far larger than SNA's (5,532,646), making LAX a potentially larger absolute opportunity for terminal investment.

---

### Assumptions and limits

- **Time periods**: P1 (passenger growth) and P3 (seat lag) compare CY2025 to pre-COVID CY2019. P2 (load factor) and P4 (fare premium) evaluate CY2025.
- **Scope**: Restricted to 233 US airports with at least 100,000 departing passengers in CY2025.
- **Data limitations**: Unmet demand is not measured directly; P2, P3, and P4 serve as proxies. Physical delay, runway, and gate constraints are absent due to BTS TranStats unreachability. Load factor feeds into both P2 and P3 metrics.

---

### General knowledge, not from our data

- John Wayne Airport (SNA) is subject to strict local access restrictions, including annual passenger caps and commercial flight noise curfews, which limit carrier expansion.
- Los Angeles International Airport (LAX) experiences high airspace density and terminal area ground traffic, alongside major ongoing multi-billion dollar landside modernization projects.

---

### S3 run 3: failed

**Analyst (turn 1):** What is the percentage of long haul flights out of Anchorage airport?

Tool calls: `long_haul_share({'airport': 'ANC'})` -> ok

**Agent** (12.0 s):

At Ted Stevens Anchorage International Airport (ANC), long-haul flights represent 99.1% of all international flights and an estimated range of 15.8% to 20.6% of all departures in CY2025.

### Data Summary

| Metric | Value |
| :--- | :--- |
| Airport | Ted Stevens Anchorage International Airport (ANC) |
| Time Period | CY2025 |
| Long-Haul Share of International Flights | 99.1% |
| Long-Haul Share of All Departures (Range) | 15.8% – 20.6% |
| Total Long-Haul Flights | 38,465 |
| Long-Haul Cargo Flights | 35,104 |
| Long-Haul Passenger Flights | 3,361 |
| Total International Flights | 38,809 |
| Domestic Departures | 73,934 |
| International Departures | 14,067 |
| Total Departures | 88,001 |

### Why
* **Cargo Operations**: Heavy cargo operations drive long-haul traffic at ANC, accounting for 35,104 of the 38,465 long-haul flights, while long-haul passenger flights account for 3,361.
* **International Distance Structure**: Virtually all international activity at ANC involves routes over 3,000 statute miles, driving the 99.1% international long-haul share.

### Assumptions and Limits
* **Period**: All flight counts and shares are for Calendar Year 2025.
* **Definitions**: Long-haul is defined as a great-circle distance of 3,000 or more statute miles. Cargo is identified using a rule of thumb (a carrier-route with flights and zero passengers; belly cargo on passenger flights is counted as passenger).
* **Data Limitations**: International flights are counted in both directions (to and from the airport). Destination distance data is available only for international flights in this dataset, so domestic legs over 3,000 miles cannot be tracked; hence, the overall departure share is presented as a range (15.8% lower bound to 20.6% upper bound). Long-haul share is an independent metric and is not part of the Capacity Pressure Score.

### General knowledge, not from our data
Anchorage serves as a critical transpacific refueling stop and logistics hub for global air freight due to its location along great-circle flight paths connecting Asia and North America.

---

### S4 run 3: failed

**Analyst (turn 1):** What is the unmet flight demand in SFO airport and why?

Tool calls: `get_airport_score({'airport': 'SFO'})` -> ok

**Agent** (13.5 s):

Unmet flight demand is not directly measured in our data; instead, load factor (P2), seat lag (P3), and fare premium (P4) serve as proxies for demand pressure. San Francisco International Airport (SFO) earns a Capacity Pressure Score of 61.3 out of 100 (ranked #72 nationally out of 233 in-scope airports, based on 4 of 4 parts), driven primarily by high load factors and elevated fare premiums despite passenger traffic remaining below 2019 levels.

### SFO Capacity Pressure Score & Metrics

| Metric | Value / Share | Percentile / Rank |
| :--- | :--- | :--- |
| **Capacity Pressure Score** | 61.3 (based on 4 of 4 parts) | National Rank: #72 of 233 |
| **CY2025 Departing Passengers** | 26,493,111 | — |
| **P1 Passenger Growth (2025 vs 2019)** | -5.0% | 17.6th percentile |
| **P2 Load Factor (2025)** | 82.3% | 85.4th percentile |
| **P3 Seat Lag (2025 vs 2019)** | 0.2 percentage points | 70.4th percentile |
| **P4 Fare Premium vs Distance (2025)** | 11.8% (68 fare markets) | 71.8th percentile |

---

### Why

* **P1 Passenger Growth (-5.0%, 17.6th percentile):** Total departing passenger volume in CY2025 (26,493,111) remains 5.0% below pre-pandemic CY2019 levels (27,877,799), keeping SFO's total volume recovery lower than many peer airports nationally.
* **P2 Load Factor (82.3%, 85.4th percentile):** Flights at SFO are consistently full, with an average load factor of 82.3% in 2025. This ranks in the 85.4th percentile nationwide, indicating strong demand pressure relative to available seats.
* **P3 Seat Lag (+0.2%, 70.4th percentile):** Passenger growth has slightly outpaced seat growth relative to 2019 baseline levels by 0.2 percentage points, pointing to minor capacity tightness.
* **P4 Fare Premium (+11.8%, 71.8th percentile):** Average airfares at SFO are 11.8% higher than expected given distance across 68 analyzed contiguous-US markets, putting SFO in the 71.8th percentile. Above-average fares serve as another proxy for high demand relative to supply.

---

### Assumptions and Limits

* **Unmet Demand Proxies:** Unmet demand is not directly recorded; load factor (P2), seat lag (P3), and fare premium (P4) act as proxies.
* **Demand Pressure vs. Congestion:** The Capacity Pressure Score measures demand pressure (growth and flight fullness), not operational or physical congestion. Delay, runway capacity, and gate availability data are not included (BTS TranStats delay sources could not be reached).
* **In-Scope Baseline:** Analysis is based on 233 US airports with at least 100,000 departing passengers in CY2025, using CY2019 as the pre-COVID baseline. Load factor feeds into both P2 and P3.
* **Investment Context:** A high score points to demand pressure, not a building or terminal expansion mandate. Large hub airports like SFO may represent substantial absolute investment opportunities even with mid-tier national scores.
* **Separate Trend:** The Jan–Aug 2026 trend (passengers up 0.0%, load factor 81.5% vs 82.4% in 2025) is reported separately and is not part of the score.

---

### General Knowledge, Not From Our Data

* SFO serves as a key international hub for United Airlines and acts as a primary West Coast gateway for transpacific routes.
* SFO's parallel runways are positioned closely together, which frequently leads to ground delay programs and operational compression during weather conditions involving low cloud ceilings or fog.

---

