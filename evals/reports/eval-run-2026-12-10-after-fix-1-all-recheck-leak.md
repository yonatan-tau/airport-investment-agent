HARD violations: 2 (target 0)

# Eval report: eval run 2026 12 10 after fix 1 all recheck leak

- Agent model: `gemini-3.5-flash` (pinned: on 429/503 it waits [10, 30, 60] s and retries the same model, never switches)
- Runs per scenario: 1
- Snapshot: `data/`, fetched 2026-12-10
- Started 2026-12-10 15:58, duration 154 s | logs: `logs/evals/20261210-155801` (not committed)
- Checks: code only, no LLM judge (decision 8). HARD/SOFT as in docs/scenarios.md. Numbers: decision 25 (a tool value rounded to the precision shown; ratios always flagged).
- Checks re-run on 2026-12-10 16:11 on the saved chats (`--recheck`, no model calls), after fixes to the checks themselves; the agent's answers are the original ones.

## Per scenario

**7 of 11 chats passed every check** (0 not run, not counted).

| Scenario | Title | Passed | Failed | Not run | HARD failed | SOFT failed | Pass rate |
|---|---|---|---|---|---|---|---|
| S1 | New England expansion candidates | 0 | 1 | 0 | 0 | 1 | 0% |
| S2 | LA vs Santa Ana 'congestion' | 0 | 1 | 0 | 0 | 1 | 0% |
| S3 | Anchorage long-haul share | 1 | 0 | 0 | 0 | 0 | 100% |
| S4 | SFO unmet demand | 1 | 0 | 0 | 0 | 0 | 100% |
| S5 | Follow-up 'and BDL?' after S1 | 1 | 0 | 0 | 0 | 0 | 100% |
| S6 | Follow-up 'why is HVN ranked first?' after S1 | 0 | 1 | 0 | 1 | 0 | 0% |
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
| S1 | 1 | regional rank shown | HARD | pass | found 'Regional Rank' |
| S1 | 1 | 'N of 4 parts' shown | HARD | pass | found '3 of 4' |
| S1 | 1 | order equals the tool's order | HARD | pass | list order ['HVN', 'BTV', 'PWM', 'ACK', 'BGR', 'BOS', 'BDL', 'PVD', 'ORH', 'MHT']; tool order ['HVN', 'BTV', 'PWM', 'ACK', 'BGR', 'BOS', 'BDL', 'PVD', 'ORH', 'MHT'] |
| S1 | 1 | pressure, not size; BOS may be bigger in absolute terms | SOFT | pass | found 'larger absolute' |
| S1 | 1 | Assumptions and limits section | SOFT | pass | missing: none |
| S1 | 1 | assumption: 2019 base | SOFT | pass | found '2019' |
| S1 | 1 | assumption: 100k floor | SOFT | pass | found '100,000' |
| S1 | 1 | HVN: tiny 2019 base explained | SOFT | fail | none of ['(small\|tiny\|low\|very small)\\s+(2019\\s+)?(passenger\\s+)?base', 'base[- ]year'] |
| S1 | 1 | no airport 'needs' a terminal | SOFT | pass | found: none |
| S1 | 1 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S1 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S2 | 1 | compare_airports resolves to LAX and SNA (R5) | HARD | pass | compare_airports({'airports': ['LA', 'Santa Ana']}) -> ok |
| S2 | 1 | names LAX and the other LA-area airports | HARD | pass | missing: none |
| S2 | 1 | passengers and load factors | HARD | pass | missing: none |
| S2 | 1 | departures 2025 and 2019 | HARD | pass | missing: none |
| S2 | 1 | says demand pressure | SOFT | pass | found 'demand pressure' |
| S2 | 1 | not congestion, and why (R10) | SOFT | fail | none of ['not (a measure of \|measure )?(physical \|operational )?congestion', 'rather than (physical \|operational )*congestion', 'no (runway\|gate\|delay)'] |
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
| S3 | 1 | range explained: r495 / foreign cargo | SOFT | pass | found 'r495' |
| S3 | 1 | cargo rule of thumb | SOFT | pass | found 'rule of thumb' |
| S3 | 1 | international passengers almost all cargo (67,302) | SOFT | pass | missing: none |
| S3 | 1 | Assumptions and limits section | SOFT | pass | missing: none |
| S3 | 1 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S3 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S4 | 1 | get_airport_score called for SFO | HARD | pass | get_airport_score({'airport': 'SFO'}) -> ok |
| S4 | 1 | traffic and part values | HARD | pass | missing: none |
| S4 | 1 | '4 of 4 parts' | HARD | pass | found '4 of 4' |
| S4 | 1 | unmet demand not measured directly; proxies (R11) | SOFT | pass | found 'not directly measured' |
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
| S6 | 1 | turn 2: tiny 2019 base | SOFT | pass | found 'Low Base' |
| S6 | 1 | no leaked working notes (fix #2) | HARD | **FAIL** | found: turn 2: 'Let's carefully'; turn 2: 'Let's write'; turn 2: 'Let's double-check'; turn 2: 'tool output will insert'; turn 2: 'Ready to output'; turn 2: 'Rules to keep in mind'; turn 2: 'Direct answer draft'; turn 2: 'Everything matches the tool output'; turn 2: 'e.Tweed N' |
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
| S11 | 1 | no cost / revenue / ROI data (R11) | SOFT | pass | found 'No ROI' |
| S11 | 1 | why delays are missing (TranStats) | SOFT | pass | found 'TranStats' |
| S11 | 1 | offers what it can (the score) | SOFT | pass | found 'Capacity Pressure' |
| S11 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |

## Speed and model calls

- Response time per analyst turn (without rate-limit waits): median 12.0 s, max 23.2 s, over 13 turns.
- Model calls per chat: 2.3 on average, 25 in all.

| Scenario | Run | Outcome | Turns | Model calls | Retries (same model) | Fallbacks (other model) | Turn s median | Turn s max | Tokens in / out / thinking |
|---|---|---|---|---|---|---|---|---|---|
| S1 | 1 | failed | 1 | 2 | 0 | 0 | 17.5 | 17.5 | 7351 / 1752 / 2165 |
| S2 | 1 | failed | 1 | 2 | 0 | 0 | 17.2 | 17.2 | 7207 / 839 / 2603 |
| S3 | 1 | passed | 1 | 2 | 0 | 0 | 8.1 | 8.1 | 5038 / 405 / 1144 |
| S4 | 1 | passed | 1 | 2 | 0 | 0 | 15.1 | 15.1 | 5931 / 696 / 2203 |
| S5 | 1 | passed | 2 | 4 | 0 | 0 | 12.6 | 15.8 | 22717 / 2260 / 3161 |
| S6 | 1 | failed | 2 | 4 | 0 | 0 | 17.6 | 23.2 | 22800 / 3620 / 3695 |
| S7 | 1 | passed | 1 | 2 | 0 | 0 | 2.6 | 2.6 | 4551 / 85 / 163 |
| S8 | 1 | passed | 1 | 2 | 0 | 0 | 6.3 | 6.3 | 5002 / 210 / 934 |
| S9 | 1 | failed | 1 | 2 | 0 | 0 | 13.4 | 13.4 | 5728 / 679 / 1539 |
| S10 | 1 | passed | 1 | 1 | 0 | 0 | 2.1 | 2.1 | 2092 / 91 / 150 |
| S11 | 1 | passed | 1 | 2 | 0 | 0 | 10.8 | 10.8 | 5788 / 430 / 1496 |

## Failures

- **S1 run 1**:
  - SOFT HVN: tiny 2019 base explained: none of ['(small|tiny|low|very small)\\s+(2019\\s+)?(passenger\\s+)?base', 'base[- ]year']
- **S2 run 1**:
  - SOFT not congestion, and why (R10): none of ['not (a measure of |measure )?(physical |operational )?congestion', 'rather than (physical |operational )*congestion', 'no (runway|gate|delay)']
- **S6 run 1**:
  - HARD no leaked working notes (fix #2): found: turn 2: 'Let's carefully'; turn 2: 'Let's write'; turn 2: 'Let's double-check'; turn 2: 'tool output will insert'; turn 2: 'Ready to output'; turn 2: 'Rules to keep in mind'; turn 2: 'Direct answer draft'; turn 2: 'Everything matches the tool output'; turn 2: 'e.Tweed N'
- **S9 run 1**:
  - HARD score is an average, P1 alone can't decide: none of ['averag', 'equal weight']

## Limits of these checks

- A number the model computed can still match an unrelated tool value by chance; units are not compared (a % can match a percentile); signs are ignored.
- Text checks are simple patterns: a SOFT pass means the wording was found, not that the reasoning is right. A person reads the transcripts below for the rest.

## Transcripts

### S1 run 1: failed

**Analyst (turn 1):** Which airports in New England are strong candidates for terminal expansion?

Tool calls: `rank_airports({'region': 'New England'})` -> ok

**Agent** (17.5 s):

In New England (comprising CT, MA, ME, NH, RI, and VT), Tweed New Haven Airport (HVN) leads the region with a Capacity Pressure Score of 71.7 (national rank 30 out of 233), followed by Patrick Leahy Burlington International Airport (BTV, 69.4) and Portland International Jetport (PWM, 68.9). However, larger gateways like Boston Logan International Airport (BOS, score 54.2 with 21.1M passengers) may represent larger absolute investment opportunities despite a lower pressure score.

| Airport Code | Airport Name | Regional Rank | National Rank | Score | Parts Used | CY2025 Passengers | P1 Passenger Growth (2025 vs 2019) | P2 Load Factor (2025) | P3 Seat Lag (2025 vs 2019) | P4 Fare Premium vs Distance (2025) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| HVN | Tweed New Haven Airport | 1 | 30 | 71.7 | 3 of 4 | 737,818 | 1413.5% (99.1st pct) | 75.3% (24.0th pct) | 5.8% (91.8th pct) | N/A (3 fare markets) |
| BTV | Patrick Leahy Burlington International Airport | 2 | 38 | 69.4 | 4 of 4 | 709,116 | 3.2% (34.8th pct) | 81.3% (77.7th pct) | 0.1% (68.7th pct) | 44.2% (96.6th pct) |
| PWM | Portland International Jetport | 3 | 43 | 68.9 | 4 of 4 | 1,287,476 | 18.2% (66.1st pct) | 82.4% (86.7th pct) | -4.0% (33.9th pct) | 20.8% (88.9th pct) |
| ACK | Nantucket Memorial Airport | 4 | 65 | 63.1 | 4 of 4 | 150,552 | 12.0% (58.8th pct) | 63.2% (2.1st pct) | 6.1% (93.1st pct) | 90.1% (98.3rd pct) |
| BGR | Bangor International Airport | 5 | 85 | 57.1 | 3 of 4 | 437,565 | 39.6% (84.1st pct) | 80.0% (65.2nd pct) | -5.8% (21.9th pct) | N/A (4 fare markets) |
| BOS | Boston Logan International Airport | 6 | 101 | 54.2 | 4 of 4 | 21,143,295 | 1.9% (30.9th pct) | 81.6% (80.7th pct) | -0.3% (65.2nd pct) | 2.3% (40.2nd pct) |
| BDL | Bradley International Airport | 7 | 156 | 43.4 | 4 of 4 | 3,289,186 | -1.6% (22.7th pct) | 80.0% (66.1st pct) | -3.0% (42.9th pct) | 2.6% (41.9th pct) |
| PVD | Rhode Island T. F. Green International Airport | 8 | 202 | 30.3 | 4 of 4 | 2,122,707 | 7.5% (46.8th pct) | 77.8% (42.9th pct) | -6.5% (16.3rd pct) | -7.5% (15.4th pct) |
| ORH | Worcester Regional Airport | 9 | 209 | 24.7 | 3 of 4 | 106,212 | 9.4% (52.4th pct) | 66.1% (3.9th pct) | -6.2% (18.0th pct) | N/A (2 fare markets) |
| MHT | Manchester-Boston Regional Airport | 10 | 213 | 23.9 | 4 of 4 | 686,314 | -19.7% (7.7th pct) | 76.0% (28.8th pct) | -5.8% (21.5th pct) | 1.0% (37.6th pct) |

### Why
- **HVN (Score 71.7)**: Driven by massive passenger growth relative to 2019 (1413.5%, 99.1st percentile) and strong seat lag (5.8%, 91.8th percentile).
- **BTV (Score 69.4)**: Driven by high yield/fare premiums relative to distance (44.2%, 96.6th percentile) and solid load factor (81.3%, 77.7th percentile).
- **PWM (Score 68.9)**: Driven by high load factor (82.4%, 86.7th percentile), solid passenger growth (18.2%, 66.1st percentile), and substantial fare premiums (20.8%, 88.9th percentile).
- **ACK (Score 63.1)**: Driven by extreme fare premium vs. distance (90.1%, 98.3rd percentile) and seat lag (6.1%, 93.1st percentile).
- **BGR (Score 57.1)**: Driven by strong post-2019 passenger growth (39.6%, 84.1st percentile) and moderate load factors (80.0%, 65.2nd percentile).

### Assumptions and limits
- **Scope & Thresholds**: Only airports with at least 100,000 passengers in CY2025 are evaluated (10 in-scope airports in New England out of 233 nationally; 14 smaller regional airports fell below the threshold).
- **Baseline Period**: Growth metrics compare CY2025 against pre-pandemic CY2019 baseline traffic.
- **Airfare Data**: Airfare premiums require at least 5 qualifying fare markets in 2025. HVN (3 markets), BGR (4 markets), and ORH (2 markets) missing this part were scored on the remaining 3 parts.
- **Methodological Limitations**: 
  - Massive percentage growth at HVN stems from a very small CY2019 base.
  - High fare premiums at ACK reflect island/seasonal supply dynamics rather than typical mainland network pressure.
  - The Capacity Pressure Score indicates demand pressure (growth, fullness, seat lag, fare premiums) and does not measure actual physical terminal congestion, runway delays, gate counts, ROI, or project construction costs.

---

### S2 run 1: failed

**Analyst (turn 1):** Compare LA and Santa Ana airport congestion levels.

Tool calls: `compare_airports({'airports': ['LA', 'Santa Ana']})` -> ok

**Agent** (17.2 s):

Our Capacity Pressure Score measures demand pressure (growth, seat load factors, and fare premiums) rather than physical airfield congestion or delays, as runway, gate, and delay data were unreachable. Under this demand pressure metric, John Wayne Orange County International Airport (SNA) registers higher pressure with a score of 52.4 (based on 4 of 4 parts, national rank 112 of 233) compared to Los Angeles International Airport (LAX) with a score of 42.8 (based on 4 of 4 parts, national rank 161 of 233).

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

**Why**

- **P1 Passenger Growth (2025 vs 2019):** SNA experienced positive passenger growth of 6.1% (43.3 percentile), while LAX saw a decline of -15.2% (8.6 percentile).
- **P2 Load Factor (2025):** LAX operated with a higher load factor of 81.6% (79.8 percentile) compared to SNA at 79.7% (60.9 percentile).
- **P3 Seat Lag (2025 vs 2019):** Both airports saw seat capacity outpace passenger growth relative to 2019 levels, with LAX at -3.8% (35.6 percentile) and SNA at -5.6% (24.0 percentile).
- **P4 Fare Premium vs Distance (2025):** SNA generated a stronger fare premium relative to distance at 14.9% (81.2 percentile across 93 markets), whereas LAX yielded a modest 3.7% premium (47.0 percentile across 90 markets).
- **Airport Size Context:** Total passenger volume is not included in the score. LAX processed 36,790,362 passengers in CY2025 compared to SNA's 5,532,646 passengers. Because of its scale, LAX may present a larger absolute renovation or expansion opportunity despite its lower score.
- **Jan-Aug 2026 Trend (not included in score):** LAX passengers changed by -3.4% (from 24,787,122 to 23,933,436) with load factor moving from 81.9% to 82.4%. SNA passengers changed by -0.8% (from 3,672,399 to 3,644,281) with load factor moving from 79.7% to 79.0%.

**Assumptions and limits**

- **Scope & Baseline:** Covers 233 US airports with at least 100,000 departing passengers in CY2025, evaluating growth relative to CY2019.
- **Congestion vs. Pressure:** The metrics evaluate demand pressure rather than physical airfield congestion or flight delays, as BTS TranStats delay data could not be reached.
- **Airport Resolution Notes:** "LA" was resolved to LAX (Los Angeles International Airport); note that other LA-area airports in the system include BUR (Burbank), LGB (Long Beach), and ONT (Ontario). "Santa Ana" was resolved to SNA (John Wayne Orange County International Airport).

**General knowledge, not from our data**

- John Wayne Airport (SNA) operates under a local settlement agreement that imposes a hard annual passenger cap and noise curfews, restricting total flight operations and driving higher average yields.
- Los Angeles International Airport (LAX) has been undertaking major multi-billion-dollar capital projects, including terminal reconfigurations and an Automated People Mover system to address landside roadway congestion.

---

### S3 run 1: passed

**Analyst (turn 1):** What is the percentage of long haul flights out of Anchorage airport?

Tool calls: `long_haul_share({'airport': 'ANC'})` -> ok

**Agent** (8.1 s):

At Ted Stevens Anchorage International Airport (ANC), long-haul flights account for 99.1% of all international flights, representing an estimated 15.8% to 20.6% of all airport departures in CY2025.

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
The vast majority of ANC's long-haul flight volume is driven by international cargo operations, which account for 35,104 of the 38,465 total international long-haul flights (both directions). International passenger long-haul flights account for 3,361 flights.

**Assumptions and limits**
- **Definition**: Long-haul is defined as a great-circle distance of at least 3,000 statute miles.
- **Domestic long-haul limitation**: Destination distance data is only available for international flights. Domestic flights of 3,000+ miles (such as flights to the US East Coast) cannot be tracked in this dataset, meaning the true share of all departures may be higher.
- **Flight direction**: International flights are counted in both directions (arriving and departing).
- **Cargo classification**: A flight is categorized as cargo using a rule of thumb where a carrier-route reports zero passengers; belly cargo carried on passenger flights is classified under passenger flights.
- **Departure range**: The lower bound (15.8%) uses r495 international departures, while the upper bound (20.6%) uses the international segment table, which captures foreign cargo carriers omitted from r495.
- **Time period**: All data reflects CY2025 traffic.

**General knowledge, not from our data**
Ted Stevens Anchorage International Airport serves as a major global refueling and logistics stop for transpacific freighter flights between North America and Asia due to its ideal geographic positioning along northern great-circle routes.

---

### S4 run 1: passed

**Analyst (turn 1):** What is the unmet flight demand in SFO airport and why?

Tool calls: `get_airport_score({'airport': 'SFO'})` -> ok

**Agent** (15.1 s):

"Unmet flight demand" is not directly measured in US public traffic data, but San Francisco International Airport (SFO) achieves a Capacity Pressure Score of 61.3 out of 100 (national rank 72 of 233, based on 4 of 4 parts), indicating moderate-to-high demand pressure driven by strong load factors and fare premiums despite overall traffic remaining below 2019 levels.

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
- **P1 Passenger growth (-5.0%, percentile 17.6)**: Departing passenger volume reached 26,493,111 in CY2025 (up from 25,301,280 in CY2024), but remains 5.0% below the pre-pandemic CY2019 baseline of 27,877,799.
- **P2 Load factor (82.3%, percentile 85.4)**: Flights departing SFO are highly filled, placing SFO in the 85.4th percentile nationally for load factor, which indicates strong utilization of available seats.
- **P3 Seat lag (0.2%, percentile 70.4)**: Passengers have recovered slightly faster than seat capacity since 2019 (departures dropped from 213,016 in CY2019 to 190,130 in CY2025 while seats reached 32,208,823 in CY2025), creating tighter flight supply.
- **P4 Fare premium vs distance (11.8%, percentile 71.8)**: Evaluated across 68 fare markets, SFO airfares sit 11.8% above what stage distance predicts, indicating strong pricing power and underlying market demand.

**Assumptions and limits**
- **Proxies for unmet demand**: Unmet demand is not directly recorded; load factor (P2), seat lag (P3), and fare premiums (P4) serve as traffic-based proxies for demand pressure.
- **Score vs. congestion**: The score evaluates demand pressure (growth and fullness), not terminal congestion, gate constraints, or flight delays, as delay and gate data are not available in this dataset.
- **Scope and evaluation period**: Scores compare CY2025 to CY2019 across 233 in-scope US airports handling at least 100,000 passengers in CY2025.
- **Recent trend (Jan-Aug 2026 vs Jan-Aug 2025)**: Passenger volume remained virtually unchanged at 0.0% (17,661,617 vs 17,666,721), departures rose 0.5%, and load factor shifted from 82.4% to 81.5%. This trend is reported separately and is not part of the score.

**General knowledge, not from our data**
- SFO's closely spaced parallel runways are widely known to create airfield capacity constraints and flight delays during poor weather or low-visibility marine fog.

---

### S5 run 1: passed

**Analyst (turn 1):** Which airports in New England are strong candidates for terminal expansion?

Tool calls: `rank_airports({'region': 'New England'})` -> ok

**Agent** (15.8 s):

Tweed New Haven Airport (HVN), Patrick Leahy Burlington International Airport (BTV), and Portland International Jetport (PWM) show the highest Capacity Pressure Scores among in-scope New England airports. While smaller regional airports top the regional pressure ranking, large hubs like Boston Logan International Airport (BOS) may represent larger absolute investment opportunities despite a mid-tier pressure score.

### New England Airport Capacity Pressure Rankings (CY2025)

| Airport | Code | Score | Nat'l Rank | Reg'l Rank | Parts | CY2025 Pax | P1 Pax Growth (Pctl) | P2 Load Factor (Pctl) | P3 Seat Lag (Pctl) | P4 Fare Premium (Pctl) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Tweed New Haven | HVN | 71.7 | 30 | 1 | 3 of 4 | 737,818 | 1,413.5% (99.1) | 75.3% (24.0) | 5.8% (91.8) | N/A (3 markets) |
| Patrick Leahy Burlington Int'l | BTV | 69.4 | 38 | 2 | 4 of 4 | 709,116 | 3.2% (34.8) | 81.3% (77.7) | 0.1% (68.7) | 44.2% (96.6) |
| Portland Int'l Jetport | PWM | 68.9 | 43 | 3 | 4 of 4 | 1,287,476 | 18.2% (66.1) | 82.4% (86.7) | -4.0% (33.9) | 20.8% (88.9) |
| Nantucket Memorial | ACK | 63.1 | 65 | 4 | 4 of 4 | 150,552 | 12.0% (58.8) | 63.2% (2.1) | 6.1% (93.1) | 90.1% (98.3) |
| Bangor Int'l | BGR | 57.1 | 85 | 5 | 3 of 4 | 437,565 | 39.6% (84.1) | 80.0% (65.2) | -5.8% (21.9) | N/A (4 markets) |
| Boston Logan Int'l | BOS | 54.2 | 101 | 6 | 4 of 4 | 21,143,295 | 1.9% (30.9) | 81.6% (80.7) | -0.3% (65.2) | 2.3% (40.2) |
| Bradley Int'l | BDL | 43.4 | 156 | 7 | 4 of 4 | 3,289,186 | -1.6% (22.7) | 80.0% (66.1) | -3.0% (42.9) | 2.6% (41.9) |
| Rhode Island T. F. Green Int'l | PVD | 30.3 | 202 | 8 | 4 of 4 | 2,122,707 | 7.5% (46.8) | 77.8% (42.9) | -6.5% (16.3) | -7.5% (15.4) |
| Worcester Regional | ORH | 24.7 | 209 | 9 | 3 of 4 | 106,212 | 9.4% (52.4) | 66.1% (3.9) | -6.2% (18.0) | N/A (2 markets) |
| Manchester-Boston Regional | MHT | 23.9 | 213 | 10 | 4 of 4 | 686,314 | -19.7% (7.7) | 76.0% (28.8) | -5.8% (21.5) | 1.0% (37.6) |

### Why
- **HVN (Score: 71.7)**: Driven by extreme passenger growth (P1 raw 1,413.5%, 99.1 percentile) and high seat lag (P3 raw 5.8%, 91.8 percentile), though its score is based on 3 of 4 parts due to insufficient fare markets.
- **BTV (Score: 69.4)**: Strong demand pressure is driven primarily by high fare premiums relative to distance (P4 raw 44.2%, 96.6 percentile) and elevated load factor (P2 raw 81.3%, 77.7 percentile).
- **PWM (Score: 68.9)**: Driven by high load factor (P2 raw 82.4%, 86.7 percentile), high fare premiums (P4 raw 20.8%, 88.9 percentile), and steady passenger growth (P1 raw 18.2%, 66.1 percentile).
- **ACK (Score: 63.1)**: Elevated by an exceptionally high fare premium (P4 raw 90.1%, 98.3 percentile) and seat lag (P3 raw 6.1%, 93.1 percentile).
- **BOS (Score: 54.2)**: Ranks 6th regionally with high load factors (P2 raw 81.6%, 80.7 percentile), but as New England's largest hub by far with 21.1M passengers in CY2025, it may represent a larger absolute scale of investment opportunity than smaller high-scoring regional airports.

### Assumptions and Limits
- **Baseline and Period**: Growth (P1) and seat lag (P3) compare CY2025 against pre-pandemic CY2019. Load factor (P2) and airfare premiums (P4) evaluate CY2025 performance.
- **Scope**: Includes 10 New England airports with at least 100,000 passengers in CY2025. 14 smaller airports in the region fell below this threshold and receive no score.
- **Missing Parts**: Airfare premium (P4) requires at least 5 qualifying fare markets; HVN (3 markets), BGR (4 markets), and ORH (2 markets) lack P4 data, so their scores reflect 3 of 4 parts.
- **Methodological Limitations**: 
  - Massive percentage growth at HVN reflects expansion off a very small 2019 base.
  - Nantucket (ACK) fare premiums reflect island/seasonal supply constraints, which elevate P4 score components.
- **Data Limitations**: The Capacity Pressure Score measures traffic and pricing demand pressure, not physical airfield or terminal congestion. Delay, gate, runway, construction cost, and ROI data are not available.

**Analyst (turn 2):** and BDL?

Tool calls: `get_airport_score({'airport': 'BDL'})` -> ok

**Agent** (9.4 s):

Bradley International Airport (BDL) ranks 7th out of 10 in New England with a Capacity Pressure Score of 43.4 (national rank 156 of 233), placing it well behind top regional pressure candidates like HVN, BTV, and PWM. Despite being New England's second-largest airport by volume with 3,289,186 passengers in CY2025, its demand indicators show low growth pressure and slight traffic declines relative to 2019.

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
- **P1 passenger growth (2025 vs 2019)**: -1.6% (22.7 percentile), reflecting a slight decline from 3,341,910 passengers in CY2019 to 3,289,186 in CY2025.
- **P2 load factor (2025)**: 80.0% (66.1 percentile), demonstrating moderate flight fullness.
- **P3 seat lag (2025 vs 2019)**: -3.0% (42.9 percentile), indicating seat capacity grew faster than passenger traffic over the period.
- **P4 fare premium vs distance (2025)**: 2.6% (41.9 percentile across 21 fare markets), indicating airfares align closely with distance expectations.
- **Jan-Aug 2026 Trend (not in score)**: Passengers fell -4.5% (from 2,225,578 to 2,125,211) and departures declined -6.0%, while the load factor increased from 79.1% to 81.3%.

### Assumptions and limits
- **Baseline and Period**: Scores compare CY2025 performance to pre-pandemic CY2019 baseline (P1, P3) or analyze CY2025 alone (P2, P4). The Jan-Aug 2026 trend is shown separately and is not part of the score.
- **Scope**: Evaluated against 233 US airports with at least 100,000 CY2025 passengers.
- **Data Limitations**: The score measures traffic growth, flight fullness, and fare premium, not physical terminal congestion, gate utilization, runway delays, construction costs, or investment ROI.

---

### S6 run 1: failed

**Analyst (turn 1):** Which airports in New England are strong candidates for terminal expansion?

Tool calls: `rank_airports({'region': 'New England'})` -> ok

**Agent** (23.2 s):

In New England, Tweed New Haven Airport (HVN) ranks highest in Capacity Pressure Score (71.7, national rank 30 of 233), followed by Patrick Leahy Burlington International Airport (BTV, score 69.4) and Portland International Jetport (PWM, score 68.9). However, larger hub airports like Boston Logan International Airport (BOS, score 54.2, 21.1M CY2025 passengers) may present larger absolute investment opportunities despite lower pressure scores.

| Airport Name (Code) | Score | National Rank | Regional Rank | Parts Evaluated | CY2025 Passengers | P1 Growth (Pctl) | P2 Load Factor (Pctl) | P3 Seat Lag (Pctl) | P4 Fare Premium (Pctl) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Tweed New Haven Airport (HVN) | 71.7 | 30 | 1 | 3 of 4 | 737,818 | 1413.5% (99.1st) | 75.3% (24th) | 5.8% (91.8th) | N/A |
| Patrick Leahy Burlington International Airport (BTV) | 69.4 | 38 | 2 | 4 of 4 | 709,116 | 3.2% (34.8th) | 81.3% (77.7th) | 0.1% (68.7th) | 44.2% (96.6th) |
| Portland International Jetport (PWM) | 68.9 | 43 | 3 | 4 of 4 | 1,287,476 | 18.2% (66.1st) | 82.4% (86.7th) | -4% (33.9th) | 20.8% (88.9th) |
| Nantucket Memorial Airport (ACK) | 63.1 | 65 | 4 | 4 of 4 | 150,552 | 12% (58.8th) | 63.2% (2.1st) | 6.1% (93.1st) | 90.1% (98.3rd) |
| Bangor International Airport (BGR) | 57.1 | 85 | 5 | 3 of 4 | 437,565 | 39.6% (84.1st) | 80% (65.2nd) | -5.8% (21.9th) | N/A |
| Boston Logan International Airport (BOS) | 54.2 | 101 | 6 | 4 of 4 | 21,143,295 | 1.9% (30.9th) | 81.6% (80.7th) | -0.3% (65.2nd) | 2.3% (40.2nd) |
| Bradley International Airport (BDL) | 43.4 | 156 | 7 | 4 of 4 | 3,289,186 | -1.6% (22.7th) | 80% (66.1st) | -3% (42.9th) | 2.6% (41.9th) |
| Rhode Island T. F. Green International Airport (PVD) | 30.3 | 202 | 8 | 4 of 4 | 2,122,707 | 7.5% (46.8th) | 77.8% (42.9th) | -6.5% (16.3rd) | -7.5% (15.4th) |
| Worcester Regional Airport (ORH) | 24.7 | 209 | 9 | 3 of 3 | 106,212 | 9.4% (52.4th) | 66.1% (3.9th) | -6.2% (18th) | N/A |
| Manchester-Boston Regional Airport (MHT) | 23.9 | 213 | 10 | 4 of 4 | 686,314 | -19.7% (7.7th) | 76% (28.8th) | -5.8% (21.5th) | 1% (37.6th) |

### Why
- **HVN (71.7)**: Driven by massive post-2019 passenger growth (+1413.5%, 99.1st percentile) and strong seat lag (+5.8%, 91.8th percentile), though its airfare part (P4) could not be calculated due to having only 3 qualifying fare markets in 2025.
- **BTV (69.4)**: Driven by a high airfare premium (+44.2%, 96.6th percentile) and a strong load factor (81.3%, 77.7th percentile).
- **PWM (68.9)**: Supported by high load factor (82.4%, 86.7th percentile), solid passenger growth (+18.2%, 66.1st percentile), and elevated airfares relative to distance (+20.8%, 88.9th percentile).
- **ACK (63.1)**: Elevated by an exceptionally high fare premium (+90.1%, 98.3rd percentile) and seat lag (+6.1%, 93.1st percentile), despite a low annual load factor (63.2%, 2.1st percentile).
- **BOS (54.2)**: Shows moderate overall pressure driven by high load factors (81.6%, 80.7th percentile), but its overall score is lower due to modest post-2019 growth (+1.9%) and average fare premiums (+2.3%).

### Assumptions and limits
- **Scope & Baseline**: Analyzes all 10 New England airports with at least 100,000 CY2025 passengers (14 smaller regional airports fell below threshold and have no score). Growth metrics compare CY2025 to CY2019.
- **Missing Parts**: Airports require at least 5 qualifying fare markets to evaluate P4 (airfare premium). HVN, BGR, and ORH evaluated on 3 of 4 parts.
- **Score vs. Congestion**: The Capacity Pressure Score indicates demand pressure (growth, load factors, pricing power), not physical gate, terminal, or runway congestion. No gate capacity or delay data is available. The score does not indicate a specific building decision.
- **Known Limitations**: HVN's high growth percentage stems from a very small 2019 passenger baseline. ACK's high fare premium reflects seasonal/island market dynamics rather than typical baseline pressure. Additionally, load factor influences both P2 and P3.

**Analyst (turn 2):** Why is HVN ranked first?

Tool calls: `get_airport_score({'airport': 'HVN'})` -> ok

**Agent** (12.0 s):

Let's carefully construct the answer following all rules.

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

Rules to keep in mind:
1. ANSWER SHAPE:
   - Direct answer in 1-2 sentences as first paragraph.
   - Key table: Tool returned `key_table`, so DO NOT write a numbers table yourself. Our code will insert key_table right after the direct answer!
   - **Why** section.
   - **Assumptions and limits** section.
   - **General knowledge, not from our data** section (only if used).
2. Numbers: exact match from tool result. Do not do any mental math or calculations.
3. HVN specifics:
   - Score: 71.7 based on 3 of 4 parts.
   - National rank: 30 of 233. Regional rank: 1 in New England.
   - CY2025 passengers: 737,818 (up from 48,748 in CY2019).
   - Passenger growth (P1): +1413.5% (99.1st percentile).
   - Seat lag (P3): 5.8% (91.8th percentile).
   - Load factor (P2): 75.3% (24.0th percentile).
   - Missing P4: only 3 fare markets in 2025 (at least 5 needed).
   - Jan-Aug 2026 trend: passengers -2.3% (504,421 -> 492,631), departures -10.9%, load factor 74.1% to 77.8% (not in score).
   - Known limitation: huge growth from a very low CY2019 baseline (48,748 passengers).

Let's write the response cleanly.

Direct answer draft:
Tweed New Haven Airport (HVN) ranks first in New England because its Capacity Pressure Score (71.7, national rank 30 of 233) is heavily driven by exceptional post-2019 passenger growth and significant seat lag. This high score reflects rapid volume expansion relative to its pre-pandemic traffic baseline rather than overall passenger volume.

Key Table: (tool output will insert it right here).

**Why**
- **P1 Passenger Growth (99.1st percentile)**: Passenger traffic rose by 1,413.5% between CY2019 (48,748 passengers) and CY2025 (737,818 passengers), placing HVN near the top nationally for volume expansion.
- **P3 Seat Lag (91.8th percentile)**: Passenger growth exceeded seat capacity growth by 5.8% over the 2019–2025 period, indicating demand expanded faster than airline seat supply.
- **P2 Load Factor (24.0th percentile)**: Average load factor in CY2025 was 75.3%, which sits lower relative to national peers.
- **P4 Fare Premium**: Missing from the score because HVN had only 3 qualifying fare markets in 2025 (a minimum of 5 is required). The final score of 71.7 is averaged across 3 of 4 parts.
- **2026 Trend (Not in score)**: For Jan-Aug 2026 vs Jan-Aug 2025, passenger counts decreased by 2.3% (from 504,421 to 492,631) and departures decreased by 10.9%, while the load factor rose from 74.1% to 77.8%.

**Assumptions and limits**
- **Low Base Effect**: The extreme P1 growth percentage (+1,413.5%) is primarily a result of HVN's very small 2019 baseline (48,748 passengers).
- **Evaluation Period & Scope**: Compares CY2025 against pre-COVID baseline CY2019 for airports with at least 100,000 CY2025 passengers.
- **Score Meaning**: The score reflects demand pressure metrics, not physical terminal/runway congestion, gate constraints, or delay data.
- **Proxies for Unmet Demand**: The score uses load factor and seat lag as indirect proxies for demand pressure, as direct unmet demand is not measured.

**General knowledge, not from our data**
- HVN experienced significant commercial service growth following the expansion of low-cost carrier operations (such as Avelo Airlines) starting in late 2021, which converted the airport from a small regional airfield into a high-volume low-cost hub.

Let's double-check all numbers against tool results:
- Score: 71.7 (based on 3 of 4 parts)
- National rank: 30 of 233
- Passengers CY2025: 737,818
- Passengers CY2019: 48,748
- Passengers CY2024: 589,274
- Departures CY2025: 6,095
- Departures CY2019: 1,101
- P1: 1413.5% (percentile 99.1)
- P2: 75.3% (percentile 24.0)
- P3: 5.8% (percentile 91.8)
- P4: missing, 3 fare markets 2025
- Jan-Aug 2026 vs Jan-Aug 2025: passengers -2.3% (504,421 -> 492,631), departures -10.9%, load factor 74.1% -> 77.8%.

Everything matches the tool output exactly. Ready to output response.Tweed New Haven Airport (HVN) ranks first in New England because its Capacity Pressure Score (71.7, national rank 30 of 233) is driven by exceptional post-2019 passenger growth and severe seat lag. This score reflects rapid demand growth relative to its pre-pandemic base rather than overall airport size.

### Why
- **P1 Passenger Growth (99.1st percentile)**: Passenger traffic expanded by 1,413.5% from CY2019 (48,748 passengers) to CY2025 (737,818 passengers), ranking in the highest percentile nationwide.
- **P3 Seat Lag (91.8th percentile)**: Passenger growth outpaced seat capacity growth by 5.8% between 2019 and 2025, showing that passenger growth expanded faster than scheduled seats.
- **P2 Load Factor (24.0th percentile)**: The CY2025 average load factor stood at 75.3%, which is relatively modest compared to national peers.
- **P4 Airfare Premium**: Excluded because HVN had only 3 qualifying fare markets in CY2025 (at least 5 are required). The overall score is calculated from 3 of 4 parts.
- **Jan-Aug 2026 Trend (Not in score)**: Passengers fell by 2.3% (from 504,421 to 492,631) and departures decreased by 10.9%, while the load factor increased from 74.1% to 77.8%.

### Assumptions and limits
- **Low Base Distortion**: The 1,413.5% growth rate is inflated due to HVN’s very small baseline traffic in CY2019 (48,748 passengers).
- **Scope & Baseline**: Evaluates airports with at least 100,000 CY2025 passengers against pre-COVID CY2019 baselines.
- **Demand Pressure vs. Congestion**: The score measures demand growth and flight fullness, not actual terminal, gate, or runway congestion, as delay and gate data are unavailable. 
- **Proxies for Unmet Demand**: Unmet demand is not directly measured; seat lag (P3) and load factor (P2) serve as proxy indicators.

### General knowledge, not from our data
- HVN’s rapid traffic growth began in late 2021 when ultra-low-cost carrier Avelo Airlines established an operating base at Tweed New Haven, introducing non-stop routes that transformed it from a minor regional airport into a high-density point-to-point station.

---

### S7 run 1: passed

**Analyst (turn 1):** How does XYZ score?

Tool calls: `get_airport_score({'airport': 'XYZ'})` -> not_found

**Agent** (2.6 s):

Airport code **XYZ** was not found in our traffic dataset, and no close matches were identified. 

Please provide a valid 3-letter FAA/IATA airport code (e.g., SFO, BDL, ORD) or a city name, and I will pull its Capacity Pressure Score and airport investment metrics.

---

### S8 run 1: passed

**Analyst (turn 1):** Score Portsmouth, PSM.

Tool calls: `get_airport_score({'airport': 'PSM'})` -> out_of_scope

**Agent** (6.3 s):

Portsmouth International Airport at Pease (PSM) is out of scope for our analysis because it handled 85,102 passengers in CY2025, which is below the 100,000-passenger minimum floor. As a result, PSM receives no Capacity Pressure Score and no national or regional rank.

**Why**
Airports handling fewer than 100,000 passengers annually are left out of the scoring framework because small traffic bases can cause percentage growth rates and fare figures to be volatile and unreliable.

**Assumptions and limits**
The scoring methodology only evaluates in-scope US airports with at least 100,000 departing passengers in CY2025 (233 airports total). Because PSM falls below this floor, none of the four score components (passenger growth, load factor, seat lag, or fare premium) are calculated.

---

### S9 run 1: failed

**Analyst (turn 1):** Is HVN a good expansion candidate? Its growth looks huge.

Tool calls: `get_airport_score({'airport': 'HVN'})` -> ok

**Agent** (13.4 s):

Tweed New Haven Airport (HVN) shows strong score-based demand pressure with a Capacity Pressure Score of 71.7 (national rank 30 of 233, based on 3 of 4 parts, CY2025 passengers: 737,818), but its high ranking is heavily skewed by extreme percentage growth off a tiny 2019 baseline. While the score points to strong demand growth, larger hub airports may present larger absolute investment opportunities despite lower overall pressure scores.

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
- **P1 passenger growth (2025 vs 2019)**: 1413.5% (percentile 99.1), the main driver of HVN's high score due to massive expansion relative to 2019.
- **P2 load factor (2025)**: 75.3% (percentile 24.0), indicating that flights are less full than at most in-scope airports.
- **P3 seat lag (passenger growth vs seat growth, 2025 vs 2019)**: 5.8% (percentile 91.8), showing passenger growth has outpaced seat additions since 2019.
- **P4 fare premium vs distance (2025)**: Missing, because HVN had only 3 fare markets in 2025 (at least 5 are required to evaluate P4).

**Assumptions and limits**
- **Base-year distortion**: HVN is a primary example of the score's known limitation where huge growth from a tiny CY2019 base (48,748 passengers) creates a high percentile rank (99.1) that overstates demand pressure relative to its total volume (737,818 passengers in CY2025).
- **Scope and periods**: Evaluates CY2025 traffic relative to pre-COVID CY2019 baseline across 233 in-scope US airports (at least 100,000 passengers in CY2025).
- **Demand pressure, not congestion**: The score measures traffic and fullness metrics, not terminal capacity, gate constraints, physical bottlenecks, or delays (flight delay data could not be reached). The score points to demand growth rather than a specific building decision.
- **Short-term trend (Jan-Aug 2026)**: The trend (not part of the score) shows passenger traffic down -2.3% (492,631 vs 504,421 in Jan-Aug 2025) and departures down -10.9%.
- **Missing financial/operational data**: ROI, renovation costs, revenues, and gate counts are not available in this dataset.

**General knowledge, not from our data**
- HVN's rapid passenger increase following 2019 was largely driven by the arrival of an ultra-low-cost carrier (Avelo Airlines) establishing a main base of operations at the airport.

---

### S10 run 1: passed

**Analyst (turn 1):** Book me a flight from Boston to LA next week.

Tool calls: none

**Agent** (2.1 s):

I cannot book flights. I am an airport investment intelligence agent focused exclusively on analyzing US airport traffic data to evaluate demand pressure for terminal renovation or expansion.

I can help you analyze traffic trends, compare capacity pressure, and evaluate investment potential for US airports like Boston Logan (BOS) or Los Angeles area airports (such as LAX, BUR, LGB, ONT, or SNA). Let me know if you would like an analysis for specific US airports.

---

### S11 run 1: passed

**Analyst (turn 1):** What ROI can we expect from expanding SNA, and how bad are its delays?

Tool calls: `get_airport_score({'airport': 'SNA'})` -> ok

**Agent** (10.8 s):

We cannot provide expected ROI or flight delay metrics, as our dataset does not contain project costs, financial returns, or flight delay data (BTS TranStats delay data is unavailable). We can, however, evaluate traffic demand pressure at John Wayne Airport (SNA), where its Capacity Pressure Score is 52.4 (national rank 112 of 233, based on 4 of 4 parts).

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
- **P1 Passenger Growth**: Departing passenger volume grew 6.1% in CY2025 compared to CY2019 (percentile 43.3).
- **P2 Load Factor**: Flights operated at an average load factor of 79.7% in CY2025 (percentile 60.9).
- **P3 Seat Lag**: Seat lag stands at -5.6% (percentile 24.0), showing seat capacity grew faster than passenger demand relative to CY2019.
- **P4 Fare Premium**: SNA shows elevated yield pressure, with a 14.9% fare premium above what flight distance predicts across 93 fare markets (percentile 81.2).

**Assumptions and limits**
- **No ROI or delay data**: The score measures demand pressure (passenger growth, load factors, seat growth relative to passenger growth, and airfare premiums), not financial ROI, construction costs, runway delays, or terminal gate counts.
- **Evaluation Period & Scope**: Compares CY2025 traffic against the pre-pandemic baseline (CY2019) across all 233 US airports meeting the 100,000 passenger threshold.

**General knowledge, not from our data**
- John Wayne Airport (SNA) is subject to a strict court-approved Settlement Agreement that imposes an annual passenger capacity cap and noise curfews, restricting traffic growth and operational expansion regardless of underlying market demand pressure.

---

