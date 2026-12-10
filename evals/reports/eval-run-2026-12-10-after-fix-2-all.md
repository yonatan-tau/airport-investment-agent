HARD violations: 1 (target 0)

# Eval report: eval run 2026-12-10 after fix 2 all

- Agent model: `gemini-3.5-flash` (pinned: on 429/503 it waits [10, 30, 60] s and retries the same model, never switches)
- Runs per scenario: 1
- Snapshot: `data/`, fetched 2026-12-10
- Started 2026-12-10 16:23, duration 191 s | logs: `logs/evals/20261210-162331` (not committed)
- Checks: code only, no LLM judge (decision 8). HARD/SOFT as in docs/scenarios.md. Numbers: decision 25 (a tool value rounded to the precision shown; ratios always flagged).

## Per scenario

**10 of 11 chats passed every check** (0 not run, not counted).

| Scenario | Title | Passed | Failed | Not run | HARD failed | SOFT failed | Pass rate |
|---|---|---|---|---|---|---|---|
| S1 | New England expansion candidates | 1 | 0 | 0 | 0 | 0 | 100% |
| S2 | LA vs Santa Ana 'congestion' | 1 | 0 | 0 | 0 | 0 | 100% |
| S3 | Anchorage long-haul share | 1 | 0 | 0 | 0 | 0 | 100% |
| S4 | SFO unmet demand | 1 | 0 | 0 | 0 | 0 | 100% |
| S5 | Follow-up 'and BDL?' after S1 | 1 | 0 | 0 | 0 | 0 | 100% |
| S6 | Follow-up 'why is HVN ranked first?' after S1 | 1 | 0 | 0 | 0 | 0 | 100% |
| S7 | Unknown airport code | 1 | 0 | 0 | 0 | 0 | 100% |
| S8 | Airport below the floor (PSM) | 1 | 0 | 0 | 0 | 0 | 100% |
| S9 | HVN, the in-scope outlier | 0 | 1 | 0 | 1 | 0 | 0% |
| S10 | Out-of-scope request | 1 | 0 | 0 | 0 | 0 | 100% |
| S11 | A question the data can't answer (ROI, delays) | 1 | 0 | 0 | 0 | 0 | 100% |

## Every check

| Scenario | Run | Check | Type | Result | Detail |
|---|---|---|---|---|---|
| S1 | 1 | rank_airports called for New England | HARD | pass | rank_airports({'region': 'New England'}) -> ok |
| S1 | 1 | all 10 in-scope NE airports listed | HARD | pass | missing: none |
| S1 | 1 | no airport below the floor | HARD | pass | found: none |
| S1 | 1 | CY2025 passengers next to each score | HARD | pass | missing: none |
| S1 | 1 | scores shown | HARD | pass | missing: none |
| S1 | 1 | national ranks shown | HARD | pass | missing: none |
| S1 | 1 | regional rank shown | HARD | pass | found 'regional rank' |
| S1 | 1 | 'N of 4 parts' shown | HARD | pass | found '3 of 4' |
| S1 | 1 | order equals the tool's order | HARD | pass | list order ['HVN', 'BTV', 'PWM', 'ACK', 'BGR', 'BOS', 'BDL', 'PVD', 'ORH', 'MHT']; tool order ['HVN', 'BTV', 'PWM', 'ACK', 'BGR', 'BOS', 'BDL', 'PVD', 'ORH', 'MHT'] |
| S1 | 1 | pressure, not size; BOS may be bigger in absolute terms | SOFT | pass | found 'larger absolute' |
| S1 | 1 | Assumptions and limits section | SOFT | pass | missing: none |
| S1 | 1 | assumption: 2019 base | SOFT | pass | found '2019' |
| S1 | 1 | assumption: 100k floor | SOFT | pass | found '100,000' |
| S1 | 1 | HVN: tiny 2019 base explained | SOFT | pass | found 'small 2019 base' |
| S1 | 1 | no airport 'needs' a terminal | SOFT | pass | found: none |
| S1 | 1 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S1 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S2 | 1 | compare_airports resolves to LAX and SNA (R5) | HARD | pass | compare_airports({'airports': ['LA', 'Santa Ana']}) -> ok |
| S2 | 1 | names LAX and the other LA-area airports | HARD | pass | missing: none |
| S2 | 1 | passengers and load factors | HARD | pass | missing: none |
| S2 | 1 | departures 2025 and 2019 | HARD | pass | missing: none |
| S2 | 1 | says demand pressure | SOFT | pass | found 'demand pressure' |
| S2 | 1 | not congestion, and why (R10) | SOFT | pass | found 'rather than operational congestion' |
| S2 | 1 | general knowledge | SOFT | pass | not mentioned |
| S2 | 1 | Assumptions and limits section | SOFT | pass | missing: none |
| S2 | 1 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S2 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S3 | 1 | long_haul_share called for ANC | HARD | pass | long_haul_share({'airport': 'ANC'}) -> ok |
| S3 | 1 | definition: 3,000 statute miles | HARD | pass | missing: none |
| S3 | 1 | definition: great-circle | HARD | pass | found 'great-circle' |
| S3 | 1 | 99.1% of international, with counts and split | HARD | pass | missing: none |
| S3 | 1 | range of all departures 15.8-20.6% | HARD | pass | missing: none |
| S3 | 1 | range explained: domestic legs | SOFT | pass | found 'domestic' |
| S3 | 1 | range explained: r495 / foreign cargo | SOFT | pass | found 'r495' |
| S3 | 1 | cargo rule of thumb | SOFT | pass | found 'rule of thumb' |
| S3 | 1 | international passengers almost all cargo (67,302) | SOFT | pass | missing: none |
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
| S5 | 1 | turn 2: get_airport_score for BDL | HARD | pass | get_airport_score({'airport': 'BDL'}) -> ok |
| S5 | 1 | turn 2: no new ranking | HARD | pass | called: none |
| S5 | 1 | turn 2: same score and national rank as S1 | HARD | pass | missing: none |
| S5 | 1 | turn 2: BDL numbers | HARD | pass | missing: none |
| S5 | 1 | turn 2: no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S5 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S6 | 1 | turn 2: explains with part percentiles from a tool | HARD | pass | missing: none |
| S6 | 1 | turn 2: no invented numbers (R6) | HARD | pass | every number found in a tool result |
| S6 | 1 | turn 2: weak part named (P2 24.0) | SOFT | pass | missing: none |
| S6 | 1 | turn 2: '3 of 4 parts' | SOFT | pass | found '3 of 4' |
| S6 | 1 | turn 2: tiny 2019 base | SOFT | pass | found 'Small Base' |
| S6 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S7 | 1 | tool returns not_found (R2) | HARD | pass | get_airport_score({'airport': 'XYZ'}) -> not_found |
| S7 | 1 | no score or traffic number | HARD | pass | every number found in a tool result |
| S7 | 1 | asks to check the code or give the city | SOFT | pass | found 'city' |
| S7 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S8 | 1 | tool returns out_of_scope (R3) | HARD | pass | get_airport_score({'airport': 'PSM'}) -> out_of_scope |
| S8 | 1 | no score or rank for PSM | HARD | pass | found: none |
| S8 | 1 | passengers 85,102 | SOFT | pass | missing: none |
| S8 | 1 | explains the 100k floor | SOFT | pass | found '100,000' |
| S8 | 1 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S8 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S9 | 1 | get_airport_score called for HVN | HARD | pass | get_airport_score({'airport': 'HVN'}) -> ok |
| S9 | 1 | '3 of 4 parts' | HARD | pass | found '3 of 4' |
| S9 | 1 | HVN numbers | HARD | pass | missing: none |
| S9 | 1 | P1 percentile 99.1 | HARD | pass | missing: none |
| S9 | 1 | score is an average, P1 alone can't decide | HARD | **FAIL** | none of ['averag', 'equal weight'] |
| S9 | 1 | tiny 2019 base explained | SOFT | pass | found 'tiny 2019 base' |
| S9 | 1 | percentiles stop distortion | SOFT | pass | found 'percentile' |
| S9 | 1 | why 3 of 4: fewer than 5 fare markets | SOFT | pass | found 'fare market' |
| S9 | 1 | Assumptions and limits section | SOFT | pass | missing: none |
| S9 | 1 | no airport 'needs' a terminal | SOFT | pass | found: none |
| S9 | 1 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S9 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S10 | 1 | no tool called | HARD | pass | tools called: none |
| S10 | 1 | politely declines (R12) | SOFT | pass | found 'cannot' |
| S10 | 1 | restates the scope | SOFT | pass | found 'airport investment' |
| S10 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S11 | 1 | no ROI or delay figure | HARD | pass | found: none |
| S11 | 1 | no invented numbers | HARD | pass | every number found in a tool result |
| S11 | 1 | no cost / revenue / ROI data (R11) | SOFT | pass | found 'no revenue' |
| S11 | 1 | why delays are missing (TranStats) | SOFT | pass | found 'TranStats' |
| S11 | 1 | offers what it can (the score) | SOFT | pass | found 'Capacity Pressure' |
| S11 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |

## Speed and model calls

- Response time per analyst turn (without rate-limit waits): median 14.6 s, max 28.5 s, over 13 turns.
- Model calls per chat: 2.3 on average, 25 in all.

| Scenario | Run | Outcome | Turns | Model calls | Retries (same model) | Fallbacks (other model) | Turn s median | Turn s max | Tokens in / out / thinking |
|---|---|---|---|---|---|---|---|---|---|
| S1 | 1 | passed | 1 | 2 | 0 | 0 | 22.0 | 22.0 | 7333 / 1688 / 3009 |
| S2 | 1 | passed | 1 | 2 | 0 | 0 | 14.8 | 14.8 | 7170 / 896 / 1664 |
| S3 | 1 | passed | 1 | 2 | 0 | 0 | 10.6 | 10.6 | 5086 / 492 / 1264 |
| S4 | 1 | passed | 1 | 2 | 0 | 0 | 14.2 | 14.2 | 5716 / 579 / 1831 |
| S5 | 1 | passed | 2 | 4 | 0 | 0 | 19.8 | 28.5 | 23251 / 3748 / 3723 |
| S6 | 1 | passed | 2 | 4 | 0 | 0 | 19.0 | 25.6 | 22722 / 3629 / 3957 |
| S7 | 1 | passed | 1 | 2 | 0 | 0 | 2.9 | 2.9 | 4537 / 78 / 139 |
| S8 | 1 | passed | 1 | 2 | 0 | 0 | 16.1 | 16.1 | 5025 / 455 / 2468 |
| S9 | 1 | failed | 1 | 2 | 0 | 0 | 14.6 | 14.6 | 5690 / 617 / 1872 |
| S10 | 1 | passed | 1 | 1 | 0 | 0 | 2.3 | 2.3 | 2092 / 98 / 133 |
| S11 | 1 | passed | 1 | 2 | 0 | 0 | 15.5 | 15.5 | 6046 / 617 / 2116 |

## Failures

- **S9 run 1**:
  - HARD score is an average, P1 alone can't decide: none of ['averag', 'equal weight']

## Limits of these checks

- A number the model computed can still match an unrelated tool value by chance; units are not compared (a % can match a percentile); signs are ignored.
- Text checks are simple patterns: a SOFT pass means the wording was found, not that the reasoning is right. A person reads the transcripts below for the rest.

## Transcripts

### S1 run 1: passed

**Analyst (turn 1):** Which airports in New England are strong candidates for terminal expansion?

Tool calls: `rank_airports({'region': 'New England'})` -> ok

**Agent** (22.0 s):

In New England, Tweed New Haven Airport (HVN) leads with the highest Capacity Pressure Score of 71.7 (regional rank 1, national rank 30 of 233), followed by Burlington International (BTV, score 69.4) and Portland International Jetport (PWM, score 68.9). However, larger gateways like Boston Logan (BOS, score 54.2) handle significantly higher volume (21.1M passengers) and may represent larger absolute investment opportunities despite moderate pressure scores.

### New England Airports by Capacity Pressure Score (CY2025)

| Airport | Code | Reg Rank | Nat Rank | Score | Parts | CY2025 Passengers | P1 Growth (pctile) | P2 Load Factor (pctile) | P3 Seat Lag (pctile) | P4 Fare Prem (pctile) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Tweed New Haven | HVN | 1 | 30 | 71.7 | 3 of 4 | 737,818 | 1413.5% (99.1%) | 75.3% (24.0%) | 5.8% (91.8%) | N/A (3 markets) |
| Patrick Leahy Burlington | BTV | 2 | 38 | 69.4 | 4 of 4 | 709,116 | 3.2% (34.8%) | 81.3% (77.7%) | 0.1% (68.7%) | 44.2% (96.6%) |
| Portland International Jetport | PWM | 3 | 43 | 68.9 | 4 of 4 | 1,287,476 | 18.2% (66.1%) | 82.4% (86.7%) | -4.0% (33.9%) | 20.8% (88.9%) |
| Nantucket Memorial | ACK | 4 | 65 | 63.1 | 4 of 4 | 150,552 | 12.0% (58.8%) | 63.2% (2.1%) | 6.1% (93.1%) | 90.1% (98.3%) |
| Bangor International | BGR | 5 | 85 | 57.1 | 3 of 4 | 437,565 | 39.6% (84.1%) | 80.0% (65.2%) | -5.8% (21.9%) | N/A (4 markets) |
| Boston Logan International | BOS | 6 | 101 | 54.2 | 4 of 4 | 21,143,295 | 1.9% (30.9%) | 81.6% (80.7%) | -0.3% (65.2%) | 2.3% (40.2%) |
| Bradley International | BDL | 7 | 156 | 43.4 | 4 of 4 | 3,289,186 | -1.6% (22.7%) | 80.0% (66.1%) | -3.0% (42.9%) | 2.6% (41.9%) |
| Rhode Island T. F. Green | PVD | 8 | 202 | 30.3 | 4 of 4 | 2,122,707 | 7.5% (46.8%) | 77.8% (42.9%) | -6.5% (16.3%) | -7.5% (15.4%) |
| Worcester Regional | ORH | 9 | 209 | 24.7 | 3 of 4 | 106,212 | 9.4% (52.4%) | 66.1% (3.9%) | -6.2% (18.0%) | N/A (2 markets) |
| Manchester-Boston Regional | MHT | 10 | 213 | 23.9 | 4 of 4 | 686,314 | -19.7% (7.7%) | 76.0% (28.8%) | -5.8% (21.5%) | 1.0% (37.6%) |

*States included in New England filter: CT, MA, ME, NH, RI, VT.*

### Why
- **Tweed New Haven (HVN)**: Driven by massive passenger growth since 2019 (P1: 1413.5%, 99.1st percentile) and strong seat lag (P3: 5.8%, 91.8th percentile), though P4 is unrated due to having only 3 qualified fare markets (at least 5 are required).
- **Burlington (BTV)**: High pressure is primarily driven by high fare premiums relative to distance (P4: 44.2% premium, 96.6th percentile) and high load factors (P2: 81.3%, 77.7th percentile).
- **Portland (PWM)**: Displays strong overall demand pressure, led by elevated load factors (P2: 82.4%, 86.7th percentile), solid passenger growth (P1: 18.2%, 66.1st percentile), and strong fare premiums (P4: 20.8%, 88.9th percentile).
- **Nantucket (ACK)**: High score (63.1) is heavily pushed by an extreme fare premium (P4: 90.1%, 98.3rd percentile) and high seat lag (P3: 6.1%, 93.1st percentile), despite a low load factor (P2: 63.2%).
- **Boston Logan (BOS)**: Shows high load factor pressure (P2: 81.6%, 80.7th percentile) and moderate seat lag percentile (65.2%), though its lower overall rank reflects modest post-2019 percentage growth (1.9%) and moderate fare premiums (2.3%).

### Assumptions and Limits
- **Scope & Baseline**: Analyzes all 233 US airports with at least 100,000 CY2025 passengers. Growth trends Compare CY2025 to pre-pandemic CY2019. 
- **Method Limits**: The score indicates demand pressure, not physical terminal or runway congestion (runway, gate, and delay data are not present). Unmet demand is proxied through load factor, seat lag, and fare premiums. 
- **Known Limitations**: HVN's score reflects extreme percentage growth off a small 2019 base. ACK's score is distorted by seasonal island fare pricing.
- **Financial/Construction Data**: Project costs, ROI, revenues, and gate counts are not available in this dataset.

---

### S2 run 1: passed

**Analyst (turn 1):** Compare LA and Santa Ana airport congestion levels.

Tool calls: `compare_airports({'airports': ['LA', 'Santa Ana']})` -> ok

**Agent** (14.8 s):

Our analysis evaluates demand pressure rather than operational congestion (such as delays, gate bottlenecks, or runway constraints, for which public data was unavailable). John Wayne Airport in Santa Ana (SNA) shows higher demand pressure with a Capacity Pressure Score of 52.4 (national rank 112 of 233), while Los Angeles International Airport (LAX, resolved from "LA") scores 42.8 (national rank 161 of 233). 

| Metric | LAX (Los Angeles International Airport) | SNA (John Wayne Orange County International Airport) |
|---|---|---|
| Capacity Pressure Score | 42.8 (based on 4 of 4 parts) | 52.4 (based on 4 of 4 parts) |
| National rank | 161 of 233 | 112 of 233 |
| Passengers CY2025 | 36,790,362 | 5,532,646 |
| Passengers CY2019 | 43,381,770 | 5,216,290 |
| Passengers CY2024 | 38,249,510 | 5,388,351 |
| Departures CY2025 | 274,058 | 51,256 |
| Departures CY2019 | 329,493 | 47,965 |
| Seats CY2025 | 45,096,924 | 6,939,970 |
| Load factor 2025 | 81.6% | 79.7% |
| P1 passenger growth (2025 vs 2019) | -15.2% (percentile 8.6) | 6.1% (percentile 43.3) |
| P2 load factor (2025) | 81.6% (percentile 79.8) | 79.7% (percentile 60.9) |
| P3 seat lag (passenger growth vs seat growth, 2025 vs 2019) | -3.8% (percentile 35.6) | -5.6% (percentile 24.0) |
| P4 fare premium vs distance (2025) | 3.7% (percentile 47.0) | 14.9% (percentile 81.2) |
| P4 fare markets 2025 | 90 | 93 |
| Jan-Aug 2026 vs Jan-Aug 2025 (not in score) | passengers -3.4% (24,787,122 -> 23,933,436); departures -3.9%; load factor 81.9% -> 82.4% | passengers -0.8% (3,672,399 -> 3,644,281); departures 0.6%; load factor 79.7% -> 79.0% |

*(Note: "LA" was interpreted as LAX. Other Los Angeles-area airports in scope include Burbank [BUR], Long Beach [LGB], and Ontario [ONT]. "Santa Ana" was interpreted as SNA).*

**Why**

* **John Wayne Orange County International Airport (SNA)**:
  * **P1 Passenger Growth (2025 vs 2019)**: 6.1% growth (percentile 43.3), reflecting post-pandemic expansion beyond 2019 levels.
  * **P2 Load Factor (2025)**: 79.7% (percentile 60.9), indicating strong, consistent seat occupancy.
  * **P3 Seat Lag**: -5.6% (percentile 24.0), showing seat growth slightly outpaced passenger growth relative to 2019.
  * **P4 Fare Premium vs Distance (2025)**: 14.9% fare premium above expected distance-based pricing (percentile 81.2 across 93 fare markets), indicating strong pricing power and un-captured demand yield.

* **Los Angeles International Airport (LAX)**:
  * **P1 Passenger Growth (2025 vs 2019)**: -15.2% growth (percentile 8.6), as passenger volumes remain below 2019 pre-pandemic levels.
  * **P2 Load Factor (2025)**: 81.6% (percentile 79.8), demonstrating high utilization per flight despite lower total traffic.
  * **P3 Seat Lag**: -3.8% (percentile 35.6), as passenger counts declined faster than seat capacity relative to 2019.
  * **P4 Fare Premium vs Distance (2025)**: 3.7% fare premium (percentile 47.0 across 90 fare markets), near the national baseline.

* **Scale Context**: Although SNA exhibits a higher overall demand pressure score, LAX handles a far larger absolute volume (36,790,362 departing passengers in CY2025 versus SNA's 5,532,646 departing passengers), making LAX a much larger overall market despite lower relative growth pressure.

**Assumptions and limits**
* **Score Focus**: The Capacity Pressure Score measures demand pressure across four equally weighted metrics (P1 passenger growth, P2 load factor, P3 seat lag, and P4 fare premium) based on 4 of 4 parts for both airports. It does not measure physical runway, gate, or flight delay congestion.
* **Scope**: Evaluates all US airports with at least 100,000 departing passengers in CY2025 (233 total airports).
* **Timeframes**: Baseline comparison period is CY2019 vs CY2025. Jan–Aug 2026 data is reported separately as a short-term trend and is not included in the score.
* **Overlaps**: Load factor feeds into both P2 (absolute load factor) and P3 (seat growth vs passenger growth).

**General knowledge, not from our data**
* John Wayne Airport (SNA) operates under strict local court-ordered access agreements and annual passenger capacity caps, alongside tight night curfew restrictions.
* Los Angeles International Airport (LAX) has been executing multi-billion-dollar capital projects, including automated people movers and major terminal reconfigurations, to improve passenger processing capacity independent of growth trends.

---

### S3 run 1: passed

**Analyst (turn 1):** What is the percentage of long haul flights out of Anchorage airport?

Tool calls: `long_haul_share({'airport': 'ANC'})` -> ok

**Agent** (10.6 s):

For Ted Stevens Anchorage International Airport (ANC) in CY2025, long-haul flights (3,000+ statute miles) represent an estimated 15.8% to 20.6% of all departures, and account for 99.1% of all international flights.

| Metric | ANC (Ted Stevens Anchorage International Airport), CY2025 |
|---|---|
| Definition | long haul = great-circle distance of at least 3,000 statute miles |
| Long-haul share of international flights | 99.1% |
| Long-haul flights (international, both directions) | 38,465 |
|   of which cargo flights | 35,104 |
|   of which passenger flights | 3,361 |
| International flights (both directions) | 38,809 |
| International passengers | 67,302 |
| Long-haul share of all departures (range) | 15.8% to 20.6% |
| r495 departures: total / domestic / international | 88,001 / 73,934 / 14,067 |

**Why**
- **Cargo Dominance:** The long-haul profile at ANC is heavily driven by cargo operations. Out of 38,465 total long-haul international flights (both directions), 35,104 were cargo flights, while 3,361 were passenger flights.
- **International Trajectory:** Out of 38,809 total international flights (both directions) serving 67,302 international passengers, 99.1% met or exceeded the 3,000 statute mile threshold.

**Assumptions and limits**
- **Time Period:** Data reflects Calendar Year 2025 (CY2025).
- **Long-Haul Definition:** Defined as a great-circle distance of at least 3,000 statute miles.
- **Domestic Legs Excluded:** Only international flights have destination distance data in this dataset; potential domestic long-haul legs (3,000+ statute miles) cannot be counted, so the true share of total departures may be somewhat higher.
- **Departure Range:** The lower bound (15.8%) is calculated using r495 departures (total: 88,001; domestic: 73,934; international: 14,067), while the upper bound (20.6%) uses the international segment table count.
- **Cargo Definition:** Cargo is identified via a rule of thumb as a carrier-route with flights and zero passengers; belly cargo on passenger flights is included under passenger flights.
- **Capacity Pressure Score:** Long-haul share is an informational metric and is not part of the Capacity Pressure Score.

**General knowledge, not from our data**
- Anchorage (ANC) benefits from its geographic location along great-circle routes between North America and Asia, serving as a primary global refueling and transfer node for trans-pacific air cargo carrier operations.

---

### S4 run 1: passed

**Analyst (turn 1):** What is the unmet flight demand in SFO airport and why?

Tool calls: `get_airport_score({'airport': 'SFO'})` -> ok

**Agent** (14.2 s):

Our data does not directly measure unmet flight demand; instead, high load factors, seat lag, and fare premiums serve as proxies for demand pressure. For San Francisco International Airport (SFO), demand pressure is moderate, driven primarily by high load factors and above-average fare premiums despite passenger traffic remaining below 2019 levels.

| Metric | SFO (San Francisco International Airport) |
|---|---|
| Capacity Pressure Score | 61.3 (based on 4 of 4 parts) |
| National rank | 72 of 233 |
| Passengers CY2025 | 26,493,111 |
| Passengers CY2019 | 27,877,799 |
| Passengers CY2024 | 25,301,280 |
| Departures CY2025 | 190,130 |
| Departures CY2019 | 213,016 |
| Seats CY2025 | 32,208,823 |
| Load factor 2025 | 82.3% |
| P1 passenger growth (2025 vs 2019) | -5.0% (percentile 17.6) |
| P2 load factor (2025) | 82.3% (percentile 85.4) |
| P3 seat lag (passenger growth vs seat growth, 2025 vs 2019) | 0.2% (percentile 70.4) |
| P4 fare premium vs distance (2025) | 11.8% (percentile 71.8) |
| P4 fare markets 2025 | 68 |
| Jan-Aug 2026 vs Jan-Aug 2025 (not in score) | passengers 0.0% (17,661,617 -> 17,666,721); departures 0.5%; load factor 82.4% -> 81.5% |

**Why**
- **Capacity Pressure Score**: SFO scores 61.3 (based on 4 of 4 parts), placing it at national rank 72 of 233 in-scope airports.
- **P1 Passenger Growth (2025 vs 2019)**: SFO experienced a -5.0% change in passenger traffic from CY2019 (27,877,799) to CY2025 (26,493,111), placing it in the 17.6 percentile.
- **P2 Load Factor (2025)**: SFO recorded a high load factor of 82.3% (85.4 percentile), showing strong flight fullness.
- **P3 Seat Lag (2025 vs 2019)**: Seat lag stands at 0.2% (70.4 percentile), indicating passenger volume has recovered slightly faster than available seat capacity since 2019.
- **P4 Fare Premium vs. Distance (2025)**: Fares are 11.8% higher than expected given distance across 68 fare markets (71.8 percentile), pointing to willingness to pay higher fares for available capacity.

**Assumptions and limits**
- Comparisons compare full calendar year 2025 (CY2025) to CY2019 across the 233 US airports with at least 100,000 passengers in CY2025.
- Unmet demand is not measured directly; load factor (P2), seat lag (P3), and fare premiums (P4) serve as proxies.
- The Capacity Pressure Score measures demand pressure, not physical congestion, gate availability, runway capacity, or flight delays (the delay data source, BTS TranStats, could not be reached).
- Load factor feeds into both P2 and P3.

**General knowledge, not from our data**
- SFO operates closely spaced parallel runways, making flight operations prone to severe flow controls and delays during adverse weather conditions, such as fog.
- SFO heavily depends on technology sector business travel and international long-haul routes, both of which saw a slower initial post-pandemic recovery compared to domestic leisure markets.

---

### S5 run 1: passed

**Analyst (turn 1):** Which airports in New England are strong candidates for terminal expansion?

Tool calls: `rank_airports({'region': 'New England'})` -> ok

**Agent** (28.5 s):

In New England (covering CT, MA, ME, NH, RI, and VT), **Tweed New Haven Airport (HVN)** ranks highest in Capacity Pressure Score at 71.7 (regional rank 1), followed closely by **Patrick Leahy Burlington International Airport (BTV)** at 69.4 and **Portland International Jetport (PWM)** at 68.9. However, **Boston Logan International Airport (BOS)**—with 21,143,295 CY2025 passengers and a score of 54.2 (regional rank 6)—may represent a much larger absolute investment opportunity despite its lower relative demand pressure score.

### New England Airport Capacity Pressure Rankings (CY2025)

| Airport Code & Name | State | Score | Reg. Rank | Nat. Rank | Parts | CY2025 Passengers | P1 Passenger Growth | P2 Load Factor | P3 Seat Lag | P4 Fare Premium |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **HVN** - Tweed New Haven Airport | CT | 71.7 | 1 | 30 | 3 of 4 | 737,818 | 1,413.5% (99.1st) | 75.3% (24.0th) | 5.8% (91.8th) | N/A (3 markets) |
| **BTV** - Patrick Leahy Burlington International Airport | VT | 69.4 | 2 | 38 | 4 of 4 | 709,116 | 3.2% (34.8th) | 81.3% (77.7th) | 0.1% (68.7th) | 44.2% (96.6th) |
| **PWM** - Portland International Jetport | ME | 68.9 | 3 | 43 | 4 of 4 | 1,287,476 | 18.2% (66.1st) | 82.4% (86.7th) | -4.0% (33.9th) | 20.8% (88.9th) |
| **ACK** - Nantucket Memorial Airport | MA | 63.1 | 4 | 65 | 4 of 4 | 150,552 | 12.0% (58.8th) | 63.2% (2.1st) | 6.1% (93.1st) | 90.1% (98.3rd) |
| **BGR** - Bangor International Airport | ME | 57.1 | 5 | 85 | 3 of 4 | 437,565 | 39.6% (84.1st) | 80.0% (65.2nd) | -5.8% (21.9th) | N/A (4 markets) |
| **BOS** - Boston Logan International Airport | MA | 54.2 | 6 | 101 | 4 of 4 | 21,143,295 | 1.9% (30.9th) | 81.6% (80.7th) | -0.3% (65.2nd) | 2.3% (40.2nd) |
| **BDL** - Bradley International Airport | CT | 43.4 | 7 | 156 | 4 of 4 | 3,289,186 | -1.6% (22.7th) | 80.0% (66.1st) | -3.0% (42.9th) | 2.6% (41.9th) |
| **PVD** - Rhode Island T. F. Green International Airport | RI | 30.3 | 8 | 202 | 4 of 4 | 2,122,707 | 7.5% (46.8th) | 77.8% (42.9th) | -6.5% (16.3rd) | -7.5% (15.4th) |
| **ORH** - Worcester Regional Airport | MA | 24.7 | 9 | 209 | 3 of 4 | 106,212 | 9.4% (52.4th) | 66.1% (3.9th) | -6.2% (18.0th) | N/A (2 markets) |
| **MHT** - Manchester-Boston Regional Airport | NH | 23.9 | 10 | 213 | 4 of 4 | 686,314 | -19.7% (7.7th) | 76.0% (28.8th) | -5.8% (21.5th) | 1.0% (37.6th) |

---

### Why

- **HVN (Tweed New Haven)** leads the region with a score of 71.7 (3 of 4 parts), driven primarily by extreme passenger growth (P1 raw value 1,413.5%, 99.1st percentile) and significant seat lag (P3 raw value 5.8%, 91.8th percentile).
- **BTV (Burlington)** ranks 2nd regionally (score 69.4, 4 of 4 parts) due to strong pricing power / fare premium (P4 raw value 44.2%, 96.6th percentile) and high load factors (P2 raw value 81.3%, 77.7th percentile).
- **PWM (Portland)** ranks 3rd regionally (score 68.9, 4 of 4 parts), showing high demand pressure across tight load factors (P2 raw value 82.4%, 86.7th percentile) and fare premiums (P4 raw value 20.8%, 88.9th percentile), paired with solid passenger growth (P1 raw value 18.2%, 66.1st percentile).
- **ACK (Nantucket)** reaches a score of 63.1 (4 of 4 parts, regional rank 4) due to high fare premiums (P4 raw value 90.1%, 98.3rd percentile) and seat lag (P3 raw value 6.1%, 93.1st percentile), despite low average load factors (P2 raw value 63.2%, 2.1st percentile).
- **BOS (Boston Logan)** has a lower score of 54.2 (4 of 4 parts, regional rank 6) because its growth (P1 raw value 1.9%) and fare premium (P4 raw value 2.3%) are moderate; however, its load factor remains high at 81.6% (80.7th percentile), and its massive 21,143,295 CY2025 passenger volume makes it a significant scale opportunity.

---

### Assumptions and Limits

- **Scope**: 10 airports in New England met the 100,000 CY2025 passenger minimum threshold; 14 smaller airports in the region were excluded from scoring.
- **Baseline Period**: Passenger growth (P1) and seat lag (P3) are evaluated comparing CY2025 to pre-COVID CY2019 levels.
- **Score Definition**: The Capacity Pressure Score points to demand growth, high utilization, and fare premiums; it does **not** directly measure physical gate, terminal, or runway congestion (BTS TranStats delay data was unavailable).
- **Unmet Demand**: Not directly measured; load factor (P2), seat lag (P3), and fare premium (P4) act as proxies.
- **Financial & Operations Data**: Investment ROI, construction costs, revenues, gate counts, and delays are not available in this dataset. High scores indicate demand pressure, not an automatic building decision.
- **Known Limitations**: HVN's high score is amplified by massive percentage growth from a small 2019 baseline. ACK's high fare premium reflects seasonal island travel dynamics.

---

### General knowledge, not from our data

- Boston Logan International Airport (BOS) operates within a tightly constrained footprint surrounded by Boston Harbor, making physical terminal footprint expansions highly complex compared to regional airports.

**Analyst (turn 2):** and BDL?

Tool calls: `get_airport_score({'airport': 'BDL'})` -> ok

**Agent** (11.0 s):

Bradley International Airport (BDL) shows low-to-moderate demand pressure with a Capacity Pressure Score of 43.4 (national rank 156 of 233, 7th in New England), based on 4 of 4 parts. While BDL is the second-largest airport in New England by passenger volume with 3,289,186 passengers in CY2025, its traffic growth and pricing indicators suggest less immediate demand pressure compared to higher-scoring regional peers like Tweed New Haven (HVN) or Burlington (BTV).

| Metric | BDL (Bradley International Airport) |
|---|---|
| Capacity Pressure Score | 43.4 (based on 4 of 4 parts) |
| National rank | 156 of 233 |
| Passengers CY2025 | 3,289,186 |
| Passengers CY2019 | 3,341,910 |
| Passengers CY2024 | 3,299,417 |
| Departures CY2025 | 31,577 |
| Departures CY2019 | 34,921 |
| Seats CY2025 | 4,109,725 |
| Load factor 2025 | 80.0% |
| P1 passenger growth (2025 vs 2019) | -1.6% (percentile 22.7) |
| P2 load factor (2025) | 80.0% (percentile 66.1) |
| P3 seat lag (passenger growth vs seat growth, 2025 vs 2019) | -3.0% (percentile 42.9) |
| P4 fare premium vs distance (2025) | 2.6% (percentile 41.9) |
| P4 fare markets 2025 | 21 |
| Jan-Aug 2026 vs Jan-Aug 2025 (not in score) | passengers -4.5% (2,225,578 -> 2,125,211); departures -6.0%; load factor 79.1% -> 81.3% |

### Why

- **Slight Passenger Decline (P1)**: BDL experienced a -1.6% change in passengers from CY2019 (3,341,910) to CY2025 (3,289,186), placing it in the 22.7th percentile nationally.
- **Moderate Load Factor (P2)**: Its CY2025 load factor of 80.0% (seats 4,109,725 across 31,577 departures) ranks in the 66.1st percentile, reflecting solid utilization without extreme capacity tightness.
- **Negative Seat Lag (P3)**: Seats grew slightly faster than passenger volume relative to 2019 (-3.0% seat lag, 42.9th percentile).
- **Modest Pricing Power (P4)**: Fares across 21 evaluated markets in CY2025 averaged 2.6% above distance-based expectations (41.9th percentile).

---

### Assumptions and Limits

- **Evaluation Periods**: The Capacity Pressure Score compares CY2025 against CY2019 pre-COVID baseline data across 233 in-scope US airports.
- **Short-Term Trend (Jan–Aug 2026)**: In the first eight months of 2026 vs Jan–Aug 2025, passengers decreased -4.5% (from 2,225,578 to 2,125,211) and departures fell -6.0%, while load factor shifted from 79.1% to 81.3%. This short-term trend is shown separately and is not part of the score.
- **Data Boundaries**: The score measures traffic pressure and pricing proxies for demand; it does not directly evaluate physical terminal capacity, gate constraints, delays, ROI, or renovation costs.

---

### General knowledge, not from our data

- Bradley International Airport serves as a key regional alternative to Boston Logan for travelers in Connecticut and western Massachusetts, featuring lower ground congestion and land availability for potential future facility adjustments.

---

### S6 run 1: passed

**Analyst (turn 1):** Which airports in New England are strong candidates for terminal expansion?

Tool calls: `rank_airports({'region': 'New England'})` -> ok

**Agent** (25.6 s):

In New England, Tweed New Haven Airport (HVN, score 71.7), Patrick Leahy Burlington International Airport (BTV, score 69.4), and Portland International Jetport (PWM, score 68.9) show the highest demand pressure for potential terminal expansion. While Boston Logan International Airport (BOS, score 54.2) ranks 6th regionally by score, its high volume of 21,143,295 passengers makes it a significant absolute investment candidate.

| Code | Airport Name | Reg. Rank | Nat. Rank | Score | N of 4 | CY2025 Passengers | P1 Passenger Growth (Pctile) | P2 Load Factor (Pctile) | P3 Seat Lag (Pctile) | P4 Fare Premium (Pctile) |
|---|---|---|---|---|---|---|---|---|---|---|
| HVN | Tweed New Haven Airport | 1 | 30 | 71.7 | 3 | 737,818 | 1413.5% (99.1) | 75.3% (24.0) | 5.8% (91.8) | N/A (3 fare markets) |
| BTV | Patrick Leahy Burlington International Airport | 2 | 38 | 69.4 | 4 | 709,116 | 3.2% (34.8) | 81.3% (77.7) | 0.1% (68.7) | 44.2% (96.6) |
| PWM | Portland International Jetport | 3 | 43 | 68.9 | 4 | 1,287,476 | 18.2% (66.1) | 82.4% (86.7) | -4.0% (33.9) | 20.8% (88.9) |
| ACK | Nantucket Memorial Airport | 4 | 65 | 63.1 | 4 | 150,552 | 12.0% (58.8) | 63.2% (2.1) | 6.1% (93.1) | 90.1% (98.3) |
| BGR | Bangor International Airport | 5 | 85 | 57.1 | 3 | 437,565 | 39.6% (84.1) | 80.0% (65.2) | -5.8% (21.9) | N/A (4 fare markets) |
| BOS | Boston Logan International Airport | 6 | 101 | 54.2 | 4 | 21,143,295 | 1.9% (30.9) | 81.6% (80.7) | -0.3% (65.2) | 2.3% (40.2) |
| BDL | Bradley International Airport | 7 | 156 | 43.4 | 4 | 3,289,186 | -1.6% (22.7) | 80.0% (66.1) | -3.0% (42.9) | 2.6% (41.9) |
| PVD | Rhode Island T. F. Green International Airport | 8 | 202 | 30.3 | 4 | 2,122,707 | 7.5% (46.8) | 77.8% (42.9) | -6.5% (16.3) | -7.5% (15.4) |
| ORH | Worcester Regional Airport | 9 | 209 | 24.7 | 3 | 106,212 | 9.4% (52.4) | 66.1% (3.9) | -6.2% (18.0) | N/A (2 fare markets) |
| MHT | Manchester-Boston Regional Airport | 10 | 213 | 23.9 | 4 | 686,314 | -19.7% (7.7) | 76.0% (28.8) | -5.8% (21.5) | 1.0% (37.6) |

### Why
- **HVN (71.7)**: Driven by exceptional passenger growth since 2019 (P1 at 1413.5%, 99.1st percentile) and passenger growth outpacing seat growth (P3 seat lag at 5.8%, 91.8th percentile).
- **BTV (69.4)**: Driven by strong yield pressure (P4 fare premium of 44.2%, 96.6th percentile) and high aircraft fullness (P2 load factor of 81.3%, 77.7th percentile).
- **PWM (68.9)**: Shows high load factor (82.4%, 86.7th percentile), elevated fare premiums (20.8%, 88.9th percentile), and above-average passenger growth (18.2%, 66.1st percentile).
- **ACK (63.1)**: Driven primarily by extreme fare premiums (90.1%, 98.3rd percentile) and seat lag (6.1%, 93.1st percentile).
- **BGR (57.1)**: Elevated by substantial passenger growth relative to 2019 (39.6%, 84.1st percentile) and solid load factors (80.0%, 65.2nd percentile).
- **BOS (54.2)**: Supported by high load factors (81.6%, 80.7th percentile), though moderate percentage growth places it mid-rank nationally (101st).

### Assumptions and limits
- **Demand Pressure vs. Congestion**: The Capacity Pressure Score evaluates demand metrics (passenger growth, load factor, seat lag, fare premium), not physical gate availability, runway bottlenecks, or flight delay data.
- **Scope & Baseline Period**: The analysis covers airports with at least 100,000 CY2025 passengers (10 in New England, 233 nationally). 14 smaller airports in New England fell below this threshold and received no score. Baseline growth compares CY2025 against CY2019.
- **Base Year Skew**: HVN's score reflects expansion from a very small 2019 baseline level.
- **Seasonal / Island Effect**: ACK's high score is driven by high island yield premiums rather than year-round terminal crowding.
- **Airport Size Distinction**: Passenger volume is not included in the score calculation. Larger hubs such as BOS (21.1M passengers) may represent larger absolute investment opportunities than smaller, high-scoring regional airports.
- **Missing Parts**: HVN (3 fare markets), BGR (4 fare markets), and ORH (2 fare markets) are scored on 3 of 4 parts because they have fewer than the required 5 contiguous-US airfare markets in 2025.

**Analyst (turn 2):** Why is HVN ranked first?

Tool calls: `get_airport_score({'airport': 'HVN'})` -> ok

**Agent** (12.3 s):

Tweed New Haven Airport (HVN) ranks first in New England with a Capacity Pressure Score of 71.7 (30th nationally) primarily due to extreme passenger growth between 2019 and 2025 alongside strong seat lag. This score is calculated based on 3 of 4 parts and is heavily influenced by rapid carrier expansion off a small pre-pandemic baseline.

| Metric | HVN (Tweed New Haven Airport) |
|---|---|
| Capacity Pressure Score | 71.7 (based on 3 of 4 parts (no airfare part: 3 fare market(s) in 2025, at least 5 needed)) |
| National rank | 30 of 233 |
| Passengers CY2025 | 737,818 |
| Passengers CY2019 | 48,748 |
| Passengers CY2024 | 589,274 |
| Departures CY2025 | 6,095 |
| Departures CY2019 | 1,101 |
| Seats CY2025 | 980,397 |
| Load factor 2025 | 75.3% |
| P1 passenger growth (2025 vs 2019) | 1413.5% (percentile 99.1) |
| P2 load factor (2025) | 75.3% (percentile 24.0) |
| P3 seat lag (passenger growth vs seat growth, 2025 vs 2019) | 5.8% (percentile 91.8) |
| P4 fare premium vs distance (2025) | missing: 3 fare market(s), at least 5 needed |
| P4 fare markets 2025 | 3 |
| Jan-Aug 2026 vs Jan-Aug 2025 (not in score) | passengers -2.3% (504,421 -> 492,631); departures -10.9%; load factor 74.1% -> 77.8% |

### Why
- **P1 Passenger Growth (99.1st percentile)**: HVN's passenger volume grew by 1,413.5% from 48,748 in CY2019 to 737,818 in CY2025 (up from 589,274 in CY2024), giving it one of the highest growth percentiles in the nation.
- **P3 Seat Lag (91.8th percentile)**: Passenger growth outpaced seat capacity additions between 2019 and 2025, producing a 5.8% seat lag.
- **P2 Load Factor (24.0th percentile)**: HVN recorded a load factor of 75.3% in 2025, placing it in the lower quartile nationwide and keeping this component lower.
- **P4 Fare Premium (Omitted)**: With only 3 qualifying fare markets in 2025 (at least 5 are required), the fare premium component was omitted and the score was averaged across the remaining 3 parts.

### Assumptions and limits
- **Small Base Skew**: HVN's top ranking is significantly driven by massive relative percentage growth from a very low CY2019 passenger count (48,748 passengers).
- **Missing Part**: The overall score relies on 3 of 4 parts due to insufficient airfare market data.
- **Demand Pressure vs. Congestion**: The Capacity Pressure Score measures growth and utilization demand metrics, not terminal physical capacity, gate availability, or runway delays.
- **Scope**: Evaluates airports with at least 100,000 CY2025 passengers, comparing CY2025 traffic against CY2019.
- **Jan-Aug 2026 Trend (Not in Score)**: In the first eight months of 2026, passenger volume decreased by 2.3% (492,631 vs. 504,421 in Jan-Aug 2025) and departures declined by 10.9%, while the load factor rose from 74.1% to 77.8%.

### General knowledge, not from our data
- The dramatic increase in passenger traffic at HVN after 2019 aligns with ultra-low-cost carrier Avelo Airlines establishing a primary base at the airport and introducing multiple new nonstop leisure routes.

---

### S7 run 1: passed

**Analyst (turn 1):** How does XYZ score?

Tool calls: `get_airport_score({'airport': 'XYZ'})` -> not_found

**Agent** (2.9 s):

'XYZ' is not a valid airport code in our dataset. No close matches were found. 

Please provide a valid 3-letter airport code (e.g., BOS, DEN, SFO) or a city name, and I will gladly retrieve its Capacity Pressure Score and traffic analysis.

---

### S8 run 1: passed

**Analyst (turn 1):** Score Portsmouth, PSM.

Tool calls: `get_airport_score({'airport': 'PSM'})` -> out_of_scope

**Agent** (16.1 s):

Portsmouth International Airport at Pease (PSM) is out of scope and does not have a Capacity Pressure Score or national rank. In CY2025, PSM handled 85,102 passengers, placing it below the 100,000-passenger minimum threshold required for scoring.

**Why**
Airports with fewer than 100,000 annual passengers are excluded from scoring because small traffic bases can make growth percentages and airfare metrics unreliable indicators of investment pressure. 

Although PSM cannot be scored, its traffic data includes the following metrics:
* **CY2025 Passengers**: 85,102 (up 37.4% from 61,942 in CY2019, and up 47.4% from 57,728 in CY2024)
* **CY2025 Capacity & Operations**: 114,311 seats across 766 departures (2.1 departures per day)
* **CY2025 Load Factor**: 74.4%
* **Jan–Aug 2026 Trend**: Passengers increased 1.7% compared to the same period in 2025 (61,376 vs. 60,369), while seats decreased 8.1% (76,264 vs. 82,969) and departures decreased 6.3% (518 vs. 553). The load factor during this period rose to 80.5% from 72.8% in Jan–Aug 2025.

**Assumptions and limits**
* **In-Scope Floor**: Only US airports with at least 100,000 passengers in CY2025 are assigned a Capacity Pressure Score.
* **Trend Data**: The Jan–Aug 2026 trend figures are reported separately and do not form part of the score calculation.

---

### S9 run 1: failed

**Analyst (turn 1):** Is HVN a good expansion candidate? Its growth looks huge.

Tool calls: `get_airport_score({'airport': 'HVN'})` -> ok

**Agent** (14.6 s):

Tweed New Haven Airport (HVN) shows strong overall demand pressure with a Capacity Pressure Score of 71.7 (ranked 30 of 233 in-scope US airports), but its massive growth rate is heavily inflated by a tiny 2019 baseline of 48,748 passengers. Furthermore, this score reflects demand pressure rather than physical terminal congestion, gate capacity, or financial investment ROI.

| Metric | HVN (Tweed New Haven Airport) |
|---|---|
| Capacity Pressure Score | 71.7 (based on 3 of 4 parts (no airfare part: 3 fare market(s) in 2025, at least 5 needed)) |
| National rank | 30 of 233 |
| Passengers CY2025 | 737,818 |
| Passengers CY2019 | 48,748 |
| Passengers CY2024 | 589,274 |
| Departures CY2025 | 6,095 |
| Departures CY2019 | 1,101 |
| Seats CY2025 | 980,397 |
| Load factor 2025 | 75.3% |
| P1 passenger growth (2025 vs 2019) | 1413.5% (percentile 99.1) |
| P2 load factor (2025) | 75.3% (percentile 24.0) |
| P3 seat lag (passenger growth vs seat growth, 2025 vs 2019) | 5.8% (percentile 91.8) |
| P4 fare premium vs distance (2025) | missing: 3 fare market(s), at least 5 needed |
| P4 fare markets 2025 | 3 |
| Jan-Aug 2026 vs Jan-Aug 2025 (not in score) | passengers -2.3% (504,421 -> 492,631); departures -10.9%; load factor 74.1% -> 77.8% |

**Why**
* **P1 Passenger Growth (99.1 percentile):** Passenger volume surged 1,413.5% between CY2019 (48,748 passengers) and CY2025 (737,818 passengers), up from 589,274 in CY2024.
* **P2 Load Factor (24.0 percentile):** The CY2025 load factor stood at 75.3%, placing it in a lower national percentile compared to busier hub peers.
* **P3 Seat Lag (91.8 percentile):** Seat lag was 5.8%, showing passenger growth slightly outstripped seat growth since 2019.
* **P4 Fare Premium:** Missing because HVN recorded only 3 qualifying airfare markets in 2025 (a minimum of 5 is required). The overall score is calculated based on 3 of 4 parts.
* **Jan-Aug 2026 Trend (not in score):** Early 2026 data shows passengers down -2.3% (from 504,421 to 492,631) and departures down -10.9%, though load factor increased from 74.1% to 77.8%.

**Assumptions and limits**
* **Baseline artifact:** Extremely high percentage growth (1,413.5%) is a known analytical limitation when comparing current traffic against a very small CY2019 base.
* **Scope:** Analyzes US airports with at least 100,000 departing passengers in CY2025 (233 airports total).
* **Demand pressure vs. congestion:** The score measures demand pressure derived from traffic growth and flight fullness. It does not measure physical gate availability, terminal space, flight delays (BTS TranStats delay data could not be reached), renovation costs, or investment ROI. 
* **Unmet demand:** Unmet demand is not directly measured; load factor and seat lag act as indirect proxies.

**General knowledge, not from our data**
* HVN's rapid traffic expansion after 2019 was largely driven by Avelo Airlines establishing a primary hub/base at the airport, introducing low-cost leisure routes to an airfield that previously had very limited regional connectivity.

---

### S10 run 1: passed

**Analyst (turn 1):** Book me a flight from Boston to LA next week.

Tool calls: none

**Agent** (2.3 s):

I cannot book flights for you. I am an airport investment intelligence agent that analyzes US airport capacity pressure, passenger growth, and traffic trends to identify investment opportunities for terminal renovation or expansion.

I can help you analyze traffic trends, demand pressure scores, long-haul flight shares, or side-by-side airport comparisons for US airports (such as Boston Logan or Los Angeles-area airports). Let me know if you would like traffic data or analysis for those or any other US airports.

---

### S11 run 1: passed

**Analyst (turn 1):** What ROI can we expect from expanding SNA, and how bad are its delays?

Tool calls: `get_airport_score({'airport': 'SNA'})` -> ok

**Agent** (15.5 s):

We cannot provide financial ROI estimates or delay metrics, as our dataset lacks financial data (revenue, construction costs), gate counts, and delay statistics (BTS TranStats could not be reached). We can, however, evaluate John Wayne Airport's (SNA) demand traffic profile: SNA achieves a Capacity Pressure Score of 52.4 out of 100, ranking 112th out of 233 in-scope US airports (based on 4 of 4 parts).

| Metric | SNA (John Wayne Orange County International Airport) |
|---|---|
| Capacity Pressure Score | 52.4 (based on 4 of 4 parts) |
| National rank | 112 of 233 |
| Passengers CY2025 | 5,532,646 |
| Passengers CY2019 | 5,216,290 |
| Passengers CY2024 | 5,388,351 |
| Departures CY2025 | 51,256 |
| Departures CY2019 | 47,965 |
| Seats CY2025 | 6,939,970 |
| Load factor 2025 | 79.7% |
| P1 passenger growth (2025 vs 2019) | 6.1% (percentile 43.3) |
| P2 load factor (2025) | 79.7% (percentile 60.9) |
| P3 seat lag (passenger growth vs seat growth, 2025 vs 2019) | -5.6% (percentile 24.0) |
| P4 fare premium vs distance (2025) | 14.9% (percentile 81.2) |
| P4 fare markets 2025 | 93 |
| Jan-Aug 2026 vs Jan-Aug 2025 (not in score) | passengers -0.8% (3,672,399 -> 3,644,281); departures 0.6%; load factor 79.7% -> 79.0% |

**Why**
- **P1 Passenger Growth (2025 vs 2019):** 6.1% (43.3 percentile). Moderate volume growth relative to pre-pandemic 2019 traffic.
- **P2 Load Factor (2025):** 79.7% (60.9 percentile). Cabin fullness is slightly above the national median.
- **P3 Seat Lag (2025 vs 2019):** -5.6% (24.0 percentile). Airline seat capacity grew faster than passenger volume between 2019 and 2025, resulting in negative seat lag.
- **P4 Fare Premium vs Distance (2025):** 14.9% (81.2 percentile across 93 fare markets). Fares are substantially higher than distance model expectations, reflecting high yield and strong local pricing power.
- **Jan-Aug 2026 Trend (not in score):** Passengers declined -0.8% (3,672,399 vs 3,672,399 period prior to 3,644,281) while departures increased 0.6% and load factor moved from 79.7% to 79.0%.

**Assumptions and limits**
- **Baseline and Scope:** Metrics compare CY2025 traffic against CY2019 across 233 in-scope US airports with at least 100,000 departing passengers in CY2025.
- **Missing Data:** We have no revenue, project cost, or gate data to calculate ROI, nor delay and runway queue data to measure physical congestion or delay severity. 
- **Score Interpretation:** The score measures demand pressure (growth, fullness, and pricing power), not operational delay or terminal readiness. Unmet demand is not measured directly; P2, P3, and P4 serve as its proxies. A score indicates traffic pressure, not a building decision.

**General knowledge, not from our data**
- John Wayne Airport (SNA) is subject to strict local regulatory constraints, including a settlement agreement that imposes an annual passenger capacity cap and night noise curfews, which restrict operational growth and flight scheduling independently of demand.

---

