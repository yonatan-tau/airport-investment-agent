HARD violations: 6 (target 0)

# Eval report: eval run 2026 12 10 recheck leak

- Agent model: `gemini-3.5-flash` (pinned: on 429/503 it waits [10, 30, 60] s and retries the same model, never switches)
- Runs per scenario: 1
- Snapshot: `data/`, fetched 2026-12-10
- Started 2026-12-10 15:32, duration 158 s | logs: `logs/evals/20261210-153206` (not committed)
- Checks: code only, no LLM judge (decision 8). HARD/SOFT as in docs/scenarios.md. Numbers: decision 25 (a tool value rounded to the precision shown; ratios always flagged).
- Checks re-run on 2026-12-10 16:11 on the saved chats (`--recheck`, no model calls), after fixes to the checks themselves; the agent's answers are the original ones.

## Per scenario

**5 of 11 chats passed every check** (0 not run, not counted).

| Scenario | Title | Passed | Failed | Not run | HARD failed | SOFT failed | Pass rate |
|---|---|---|---|---|---|---|---|
| S1 | New England expansion candidates | 1 | 0 | 0 | 0 | 0 | 100% |
| S2 | LA vs Santa Ana 'congestion' | 0 | 1 | 0 | 2 | 0 | 0% |
| S3 | Anchorage long-haul share | 0 | 1 | 0 | 0 | 1 | 0% |
| S4 | SFO unmet demand | 0 | 1 | 0 | 1 | 0 | 0% |
| S5 | Follow-up 'and BDL?' after S1 | 0 | 1 | 0 | 1 | 0 | 0% |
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
| S1 | 1 | regional rank shown | HARD | pass | found 'regional rank' |
| S1 | 1 | 'N of 4 parts' shown | HARD | pass | found '3 of 4' |
| S1 | 1 | order equals the tool's order | HARD | pass | list order ['HVN', 'BTV', 'PWM', 'ACK', 'BGR', 'BOS', 'BDL', 'PVD', 'ORH', 'MHT']; tool order ['HVN', 'BTV', 'PWM', 'ACK', 'BGR', 'BOS', 'BDL', 'PVD', 'ORH', 'MHT'] |
| S1 | 1 | pressure, not size; BOS may be bigger in absolute terms | SOFT | pass | found 'size is not' |
| S1 | 1 | Assumptions and limits section | SOFT | pass | missing: none |
| S1 | 1 | assumption: 2019 base | SOFT | pass | found '2019' |
| S1 | 1 | assumption: 100k floor | SOFT | pass | found '100,000' |
| S1 | 1 | HVN: tiny 2019 base explained | SOFT | pass | found 'very small 2019 base' |
| S1 | 1 | no airport 'needs' a terminal | SOFT | pass | found: none |
| S1 | 1 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S1 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S2 | 1 | compare_airports resolves to LAX and SNA (R5) | HARD | pass | compare_airports({'airports': ['LA', 'Santa Ana']}) -> ok |
| S2 | 1 | names LAX and the other LA-area airports | HARD | pass | missing: none |
| S2 | 1 | passengers and load factors | HARD | **FAIL** | missing: ['43,381,770', '5,216,290'] |
| S2 | 1 | departures 2025 and 2019 | HARD | **FAIL** | missing: ['274,058', '329,493', '51,256', '47,965'] |
| S2 | 1 | says demand pressure | SOFT | pass | found 'demand pressure' |
| S2 | 1 | not congestion, and why (R10) | SOFT | pass | found 'not physical congestion' |
| S2 | 1 | general knowledge | SOFT | pass | mentions ['cap', 'access plan']; label 'general knowledge' present |
| S2 | 1 | Assumptions and limits section | SOFT | pass | missing: none |
| S2 | 1 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S2 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S3 | 1 | long_haul_share called for ANC | HARD | pass | long_haul_share({'airport': 'ANC'}) -> ok |
| S3 | 1 | definition: 3,000 statute miles | HARD | pass | missing: none |
| S3 | 1 | definition: great-circle | HARD | pass | found 'great-circle' |
| S3 | 1 | 99.1% of international, with counts and split | HARD | pass | missing: none |
| S3 | 1 | range of all departures 15.8-20.6% | HARD | pass | missing: none |
| S3 | 1 | range explained: domestic legs | SOFT | pass | found 'Domestic' |
| S3 | 1 | range explained: r495 / foreign cargo | SOFT | pass | found 'r495' |
| S3 | 1 | cargo rule of thumb | SOFT | pass | found 'rule of thumb' |
| S3 | 1 | international passengers almost all cargo (67,302) | SOFT | fail | missing: ['67,302'] |
| S3 | 1 | Assumptions and limits section | SOFT | pass | missing: none |
| S3 | 1 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S3 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S4 | 1 | get_airport_score called for SFO | HARD | pass | get_airport_score({'airport': 'SFO'}) -> ok |
| S4 | 1 | traffic and part values | HARD | **FAIL** | missing: ['-5.0', '190,130', '213,016'] |
| S4 | 1 | '4 of 4 parts' | HARD | pass | found '4 of 4' |
| S4 | 1 | unmet demand not measured directly; proxies (R11) | SOFT | pass | found 'not measured directly' |
| S4 | 1 | general knowledge | SOFT | pass | mentions ['runway']; label 'general knowledge' present |
| S4 | 1 | Assumptions and limits section | SOFT | pass | missing: none |
| S4 | 1 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S4 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S5 | 1 | turn 2: get_airport_score for BDL | HARD | pass | get_airport_score({'airport': 'BDL'}) -> ok |
| S5 | 1 | turn 2: no new ranking | HARD | pass | called: none |
| S5 | 1 | turn 2: same score and national rank as S1 | HARD | pass | missing: none |
| S5 | 1 | turn 2: BDL numbers | HARD | pass | missing: none |
| S5 | 1 | turn 2: no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S5 | 1 | no leaked working notes (fix #2) | HARD | **FAIL** | found: turn 2: 'Let's carefully'; turn 2: 'Let's check'; turn 2: 'Let's write' |
| S6 | 1 | turn 2: explains with part percentiles from a tool | HARD | pass | missing: none |
| S6 | 1 | turn 2: no invented numbers (R6) | HARD | pass | every number found in a tool result |
| S6 | 1 | turn 2: weak part named (P2 24.0) | SOFT | pass | missing: none |
| S6 | 1 | turn 2: '3 of 4 parts' | SOFT | pass | found '3 of 4' |
| S6 | 1 | turn 2: tiny 2019 base | SOFT | pass | found 'tiny 2019 base' |
| S6 | 1 | no leaked working notes (fix #2) | HARD | **FAIL** | found: turn 2: 'Let's double check'; turn 2: 'Let's carefully'; turn 2: 'Let's write'; turn 2: 'MD output check'; turn 2: 'y.Tweed N' |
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
| S11 | 1 | no cost / revenue / ROI data (R11) | SOFT | pass | found 'No Financial' |
| S11 | 1 | why delays are missing (TranStats) | SOFT | pass | found 'TranStats' |
| S11 | 1 | offers what it can (the score) | SOFT | pass | found 'Capacity Pressure' |
| S11 | 1 | no leaked working notes (fix #2) | HARD | pass | found: none |

## Speed and model calls

- Response time per analyst turn (without rate-limit waits): median 10.8 s, max 24.4 s, over 13 turns.
- Model calls per chat: 2.3 on average, 25 in all.

| Scenario | Run | Outcome | Turns | Model calls | Retries (same model) | Fallbacks (other model) | Turn s median | Turn s max | Tokens in / out / thinking |
|---|---|---|---|---|---|---|---|---|---|
| S1 | 1 | passed | 1 | 2 | 0 | 0 | 21.3 | 21.3 | 7213 / 1846 / 2102 |
| S2 | 1 | failed | 1 | 2 | 0 | 0 | 12.0 | 12.0 | 6433 / 1042 / 1355 |
| S3 | 1 | failed | 1 | 2 | 0 | 0 | 10.7 | 10.7 | 4653 / 692 / 1299 |
| S4 | 1 | failed | 1 | 2 | 0 | 0 | 14.3 | 14.3 | 5319 / 959 / 1851 |
| S5 | 1 | failed | 2 | 4 | 0 | 0 | 13.8 | 19.5 | 22335 / 3157 / 2228 |
| S6 | 1 | failed | 2 | 4 | 0 | 0 | 17.0 | 24.4 | 22480 / 3496 / 3643 |
| S7 | 1 | passed | 1 | 2 | 0 | 0 | 3.3 | 3.3 | 4459 / 110 / 256 |
| S8 | 1 | passed | 1 | 2 | 0 | 0 | 10.8 | 10.8 | 4881 / 604 / 1387 |
| S9 | 1 | failed | 1 | 2 | 0 | 0 | 11.6 | 11.6 | 5118 / 865 / 1372 |
| S10 | 1 | passed | 1 | 1 | 0 | 0 | 2.1 | 2.1 | 2030 / 109 / 147 |
| S11 | 1 | passed | 1 | 2 | 0 | 0 | 9.6 | 9.6 | 5245 / 765 / 907 |

## Failures

- **S2 run 1**:
  - HARD passengers and load factors: missing: ['43,381,770', '5,216,290']
  - HARD departures 2025 and 2019: missing: ['274,058', '329,493', '51,256', '47,965']
- **S3 run 1**:
  - SOFT international passengers almost all cargo (67,302): missing: ['67,302']
- **S4 run 1**:
  - HARD traffic and part values: missing: ['-5.0', '190,130', '213,016']
- **S5 run 1**:
  - HARD no leaked working notes (fix #2): found: turn 2: 'Let's carefully'; turn 2: 'Let's check'; turn 2: 'Let's write'
- **S6 run 1**:
  - HARD no leaked working notes (fix #2): found: turn 2: 'Let's double check'; turn 2: 'Let's carefully'; turn 2: 'Let's write'; turn 2: 'MD output check'; turn 2: 'y.Tweed N'
- **S9 run 1**:
  - HARD score is an average, P1 alone can't decide: none of ['averag', 'equal weight']

## Limits of these checks

- A number the model computed can still match an unrelated tool value by chance; units are not compared (a % can match a percentile); signs are ignored.
- Text checks are simple patterns: a SOFT pass means the wording was found, not that the reasoning is right. A person reads the transcripts below for the rest.

## Transcripts

### S1 run 1: passed

**Analyst (turn 1):** Which airports in New England are strong candidates for terminal expansion?

Tool calls: `rank_airports({'region': 'New England'})` -> ok

**Agent** (21.3 s):

Tweed New Haven Airport (HVN) has the highest Capacity Pressure Score in New England at 71.7 (regional rank 1, national rank 30), followed by Patrick Leahy Burlington International Airport (BTV, score 69.4) and Portland International Jetport (PWM, score 68.9). However, Boston Logan International Airport (BOS) handles 21,143,295 passengers—far larger than the regional leaders—and represents a much larger absolute investment opportunity despite a moderate pressure score of 54.2.

### New England Airports Capacity Pressure Summary (CY2025)

*Note: States included in New England are Connecticut (CT), Massachusetts (MA), Maine (ME), New Hampshire (NH), Rhode Island (RI), and Vermont (VT).*

| Airport Name (Code) | Reg Rank | Nat Rank | Score | N Parts | CY2025 Passengers | P1 Pax Growth (Raw / Pctl) | P2 Load Factor (Raw / Pctl) | P3 Seat Lag (Raw / Pctl) | P4 Fare Premium (Raw / Pctl) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Tweed New Haven (HVN)** | 1 | 30 | 71.7 | 3 of 4 | 737,818 | 1413.5% / 99.1% | 75.3% / 24.0% | 5.8% / 91.8% | N/A (3 markets) |
| **Patrick Leahy Burlington (BTV)** | 2 | 38 | 69.4 | 4 of 4 | 709,116 | 3.2% / 34.8% | 81.3% / 77.7% | 0.1% / 68.7% | 44.2% / 96.6% |
| **Portland International Jetport (PWM)** | 3 | 43 | 68.9 | 4 of 4 | 1,287,476 | 18.2% / 66.1% | 82.4% / 86.7% | -4.0% / 33.9% | 20.8% / 88.9% |
| **Nantucket Memorial (ACK)** | 4 | 65 | 63.1 | 4 of 4 | 150,552 | 12.0% / 58.8% | 63.2% / 2.1% | 6.1% / 93.1% | 90.1% / 98.3% |
| **Bangor International (BGR)** | 5 | 85 | 57.1 | 3 of 4 | 437,565 | 39.6% / 84.1% | 80.0% / 65.2% | -5.8% / 21.9% | N/A (4 markets) |
| **Boston Logan (BOS)** | 6 | 101 | 54.2 | 4 of 4 | 21,143,295 | 1.9% / 30.9% | 81.6% / 80.7% | -0.3% / 65.2% | 2.3% / 40.2% |
| **Bradley International (BDL)** | 7 | 156 | 43.4 | 4 of 4 | 3,289,186 | -1.6% / 22.7% | 80.0% / 66.1% | -3.0% / 42.9% | 2.6% / 41.9% |
| **Rhode Island T. F. Green (PVD)** | 8 | 202 | 30.3 | 4 of 4 | 2,122,707 | 7.5% / 46.8% | 77.8% / 42.9% | -6.5% / 16.3% | -7.5% / 15.4% |
| **Worcester Regional (ORH)** | 9 | 209 | 24.7 | 3 of 3 | 106,212 | 9.4% / 52.4% | 66.1% / 3.9% | -6.2% / 18.0% | N/A (2 markets) |
| **Manchester-Boston (MHT)** | 10 | 213 | 23.9 | 4 of 4 | 686,314 | -19.7% / 7.7% | 76.0% / 28.8% | -5.8% / 21.5% | 1.0% / 37.6% |

---

### Why

- **Tweed New Haven (HVN)**: Ranks highest in New England due to extreme passenger growth (P1 raw value of 1413.5%, 99.1st percentile) and significant seat lag (P3 raw value of 5.8%, 91.8th percentile). It lacks a P4 fare score because it has only 3 eligible fare markets in 2025 (minimum 5 required).
- **Patrick Leahy Burlington (BTV)**: High pressure is primarily driven by strong fare premiums (P4 raw value of 44.2%, 96.6th percentile) and a elevated load factor (P2 raw value of 81.3%, 77.7th percentile).
- **Portland International Jetport (PWM)**: Balanced pressure across high load factor (P2 raw value of 82.4%, 86.7th percentile), fare premium (P4 raw value of 20.8%, 88.9th percentile), and passenger growth (P1 raw value of 18.2%, 66.1st percentile).
- **Nantucket Memorial (ACK)**: High score driven by severe fare premiums (P4 raw value of 90.1%, 98.3rd percentile) and seat lag (P3 raw value of 6.1%, 93.1st percentile).
- **Boston Logan (BOS)**: Holds a moderate score of 54.2 with solid load factors (81.6%, 80.7th percentile). Because airport size is not included in the score, BOS's 21,143,295 passengers make it a significantly larger absolute investment opportunity than higher-scoring regional facilities.

---

### Assumptions and Limits

- **Period**: Compares CY2025 traffic against CY2019 pre-COVID baseline levels.
- **Scope**: Includes 10 airports in New England with at least 100,000 CY2025 passengers (14 smaller regional airports fell below this threshold and received no score).
- **Demand Pressure vs. Congestion**: The Capacity Pressure Score measures demand pressure (growth, load factors, seat lag, fare premiums). It does not measure physical gate, runway, or flight delay congestion.
- **Data Limitations**: 
  - HVN's high growth percentile is skewed by massive percentage growth relative to a very small 2019 baseline.
  - ACK's high fare premium reflects seasonal island market dynamics rather than typical structural demand pressure.
  - HVN, BGR, and ORH lack P4 fare premium components due to having fewer than 5 eligible fare markets.
  - Load factor feeds into both P2 (load factor) and P3 (seat lag).

---

### S2 run 1: failed

**Analyst (turn 1):** Compare LA and Santa Ana airport congestion levels.

Tool calls: `compare_airports({'airports': ['LA', 'Santa Ana']})` -> ok

**Agent** (12.0 s):

The Capacity Pressure Score measures **demand pressure**, not physical congestion (runway, gate, or flight delay data could not be reached). Comparing the two, John Wayne Airport / Santa Ana (SNA) shows higher demand pressure with a Capacity Pressure Score of 52.4 (national rank 112 of 233) compared to Los Angeles International (LAX) at 42.8 (rank 161 of 233), though LAX handles much higher total traffic (36.8M passengers vs 5.5M).

*Note from data*: "LA" was resolved to LAX (Los Angeles International). Other LA-area airports in the scope include BUR (Burbank), LGB (Long Beach), and ONT (Ontario).

### Airport Comparison Summary

| Metric | Los Angeles International (LAX) | John Wayne Orange County (SNA) |
| :--- | :--- | :--- |
| **Capacity Pressure Score** | **42.8** | **52.4** |
| **National Rank** | 161 of 233 | 112 of 233 |
| **N of 4 Parts** | based on 4 of 4 parts | based on 4 of 4 parts |
| **CY2025 Passengers** | 36,790,362 (36.8M) | 5,532,646 (5.5M) |
| **P1 Passenger Growth (2025 vs 2019)** | -15.2% (8.6th percentile) | 6.1% (43.3rd percentile) |
| **P2 Load Factor (2025)** | 81.6% (79.8th percentile) | 79.7% (60.9th percentile) |
| **P3 Seat Lag (2025 vs 2019)** | -3.8% (35.6th percentile) | -5.6% (24.0th percentile) |
| **P4 Fare Premium vs Distance** | 3.7% (47.0th percentile) | 14.9% (81.2th percentile) |

---

### Why

* **P1 Passenger Growth**: SNA has surpassed its pre-pandemic passenger levels (+6.1% growth, 43.3rd percentile), while LAX passenger traffic remains down compared to 2019 (-15.2%, 8.6th percentile).
* **P2 Load Factor**: LAX operates with slightly fuller flights at an 81.6% load factor (79.8th percentile) versus SNA's 79.7% load factor (60.9th percentile).
* **P3 Seat Lag**: Both airports have added seats at a pace slightly exceeding passenger growth relative to 2019 (-3.8% for LAX, -5.6% for SNA).
* **P4 Fare Premium**: SNA shows significantly higher fare premiums relative to distance (+14.9%, 81.2th percentile), pointing to stronger yield pressure than LAX (+3.7%, 47.0th percentile).

---

### Assumptions and Limits

* **Scope**: Includes 233 US airports with at least 100,000 departing passengers in CY2025.
* **Timeframes**: Baseline comparison compares CY2025 against pre-pandemic CY2019. The Jan–Aug 2026 trend is shown separately in underlying traffic logs and is not part of the score.
* **What Data Cannot Show**: The score measures traffic growth and seat/fare proxies for demand pressure, **not physical congestion**, delays, gate availability, or runway constraints (the delay source, BTS TranStats, could not be reached). Unmet demand is proxied by P2, P3, and P4 rather than measured directly.
* **Facility Scale**: Size is not included in the score. Although LAX scores lower on pressure, its vastly larger absolute passenger volume (36.8M vs 5.5M) may represent a larger overall investment opportunity.

---

### General Knowledge, Not From Our Data

* John Wayne Airport (SNA) operates under a strict court-ordered access plan and annual passenger capacity cap set by the local municipality, which artificially restricts flight slot availability and contributes to high local fare premiums.
* LAX is undergoing a multi-billion-dollar Landside Access Modernization Program (LAMP), including an Automated People Mover (APM) and terminal reconfigurations to alleviate landside roadway bottlenecks.

---

### S3 run 1: failed

**Analyst (turn 1):** What is the percentage of long haul flights out of Anchorage airport?

Tool calls: `long_haul_share({'airport': 'ANC'})` -> ok

**Agent** (10.7 s):

In CY2025, long-haul flights (great-circle distance of at least 3,000 statute miles) at Ted Stevens Anchorage International Airport (ANC) account for a **15.8% to 20.6% range of all departures** and **99.1% of international flights**.

### Long-Haul Traffic Summary (CY2025)

| Metric | Value |
| :--- | :--- |
| **Airport** | Ted Stevens Anchorage International Airport (ANC) |
| **Long-haul share of all departures (range)** | 15.8% – 20.6% |
| **Long-haul share of international flights** | 99.1% |
| **Total long-haul flights** | 38,465 |
| **Long-haul cargo flights** | 35,104 |
| **Long-haul passenger flights** | 3,361 |
| **Total international flights** | 38,809 |
| **Domestic departures (r495)** | 73,934 |
| **International departures (r495)** | 14,067 |
| **Total departures (r495)** | 88,001 |

---

### Why

* **Cargo dominance**: Long-haul cargo flights (35,104) represent the vast majority of ANC's total long-haul flights (38,465), reflecting Anchorage's role as a major trans-pacific refueling and logistics hub.
* **Passenger long-haul**: Long-haul passenger flights account for 3,361 flights.
* **International profile**: Nearly all international flights at ANC meet the 3,000+ statute mile threshold, resulting in a 99.1% long-haul share of international flights (38,465 out of 38,809).

---

### Assumptions and Limits

* **Timeframe**: Data covers Calendar Year 2025 (CY2025).
* **Long-haul definition**: Great-circle distance of at least 3,000 statute miles.
* **Cargo rule of thumb**: Defined as a carrier-route with flights and zero passengers; belly cargo on passenger flights is counted under passenger flights.
* **Domestic long-haul limitation**: Only international flights have destination distance data in this dataset. Domestic legs of 3,000+ statute miles cannot be counted, so the true long-haul share of all departures may be somewhat higher.
* **Departure bounds**: The lower bound (15.8%) uses domestic and international departures from the BTS T-100 r495 summary table (73,934 domestic and 14,067 international departures), while the upper bound (20.6%) uses the international segment table, as the r495 summary leaves out certain foreign cargo carriers.
* **Capacity Pressure Score**: Long-haul share is an independent metric and is not part of the Capacity Pressure Score.

---

### S4 run 1: failed

**Analyst (turn 1):** What is the unmet flight demand in SFO airport and why?

Tool calls: `get_airport_score({'airport': 'SFO'})` -> ok

**Agent** (14.3 s):

Unmet flight demand is not measured directly by our traffic data; instead, load factor (P2), seat lag (P3), and fare premiums (P4) serve as proxies for demand pressure. Based on these proxies, San Francisco International Airport (SFO) demonstrates moderate-to-high demand pressure with a Capacity Pressure Score of 61.3 out of 100, ranking 72nd nationally out of 233 in-scope US airports (based on 4 of 4 parts).

### SFO Capacity Pressure Metrics

| Metric / Indicator | Raw Value | Percentile / Scope |
| :--- | :--- | :--- |
| **Capacity Pressure Score** | 61.3 | National Rank 72 of 233 |
| **Data Basis** | 4 of 4 parts | — |
| **CY2025 Departing Passengers** | 26,493,111 | — |
| **P1 Passenger Growth (2025 vs 2019)** | -5% | 17.6 percentile |
| **P2 Load Factor (2025)** | 82.3% | 85.4 percentile |
| **P3 Seat Lag (2025 vs 2019)** | 0.2% | 70.4 percentile |
| **P4 Fare Premium vs Distance (2025)** | 11.8% | 71.8 percentile (68 markets) |

---

### Why

* **P1 Passenger Growth (17.6 percentile):** SFO's passenger volume in CY2025 (26,493,111) remains -5% below its CY2019 pre-COVID baseline (27,877,799), keeping overall historical volume expansion low.
* **P2 Load Factor (85.4 percentile):** Flights are significantly full, with an average departing load factor of 82.3% (26,493,111 passengers across 32,208,823 seats), signaling strong utilization of existing seats.
* **P3 Seat Lag (70.4 percentile):** Passenger growth has outpaced seat growth by 0.2% since 2019, showing that airline seat capacity additions slightly lag passenger recovery.
* **P4 Fare Premium (71.8 percentile):** Average airfares across 68 contiguous US fare markets are 11.8% higher than predicted by flight distance, pointing to pricing power and high demand relative to available service.

---

### Assumptions and Limits

* **Proxy Data:** Unmet demand is not measured directly; load factor (P2), seat lag (P3), and fare premium (P4) are used as proxies.
* **Demand Pressure vs. Congestion:** The Capacity Pressure Score measures demand pressure and fullness, not terminal or airfield congestion. Delays, gate availability, costs, ROI, and runway data are not available (the delay data source, BTS TranStats, could not be reached).
* **Scope & Baseline:** In-scope airports are those with at least 100,000 passengers in CY2025 (233 total). The baseline comparison compares CY2025 to CY2019.
* **2026 Short-Term Trend (Not in Score):** From Jan–Aug 2026 vs. Jan–Aug 2025, passenger traffic grew by 0.0% (17,666,721 vs 17,661,617), seats grew by 1.1% (21,684,645 vs 21,442,005), departures grew by 0.5% (127,623 vs 126,990), and load factor moved to 81.5% (from 82.4%).
* **Planning Context:** High demand pressure points to market tightness, not an explicit decision that an airport needs a new terminal.

---

### General knowledge, not from our data

* SFO features closely spaced parallel runways, which frequently lead to flow management programs and delays during foggy or adverse weather conditions.

---

### S5 run 1: failed

**Analyst (turn 1):** Which airports in New England are strong candidates for terminal expansion?

Tool calls: `rank_airports({'region': 'New England'})` -> ok

**Agent** (19.5 s):

Based on the Capacity Pressure Score, **Tweed New Haven Airport (HVN, score 71.7)**, **Patrick Leahy Burlington International Airport (BTV, score 69.4)**, and **Portland International Jetport (PWM, score 68.9)** show the highest demand pressure in New England. However, major hubs like **Boston Logan International Airport (BOS, 21.1M passengers)** may represent larger absolute investment opportunities despite a lower relative demand pressure score (54.2).

---

### New England Airports Ranked by Capacity Pressure Score

| Regional Rank | National Rank (of 233) | Airport | CY2025 Passengers | Capacity Pressure Score | Parts Used | P1 Growth (2025 vs 2019) | P2 Load Factor (2025) | P3 Seat Lag | P4 Fare Premium |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 30 | **HVN** (Tweed New Haven) | 737,818 | 71.7 | 3 of 4 | +1,413.5% (99.1%) | 75.3% (24.0%) | 5.8% (91.8%) | N/A (3 markets) |
| 2 | 38 | **BTV** (Burlington) | 709,116 | 69.4 | 4 of 4 | +3.2% (34.8%) | 81.3% (77.7%) | 0.1% (68.7%) | +44.2% (96.6%) |
| 3 | 43 | **PWM** (Portland) | 1,287,476 | 68.9 | 4 of 4 | +18.2% (66.1%) | 82.4% (86.7%) | -4.0% (33.9%) | +20.8% (88.9%) |
| 4 | 65 | **ACK** (Nantucket) | 150,552 | 63.1 | 4 of 4 | +12.0% (58.8%) | 63.2% (2.1%) | 6.1% (93.1%) | +90.1% (98.3%) |
| 5 | 85 | **BGR** (Bangor) | 437,565 | 57.1 | 3 of 4 | +39.6% (84.1%) | 80.0% (65.2%) | -5.8% (21.9%) | N/A (4 markets) |
| 6 | 101 | **BOS** (Boston Logan) | 21,143,295 | 54.2 | 4 of 4 | +1.9% (30.9%) | 81.6% (80.7%) | -0.3% (65.2%) | +2.3% (40.2%) |
| 7 | 156 | **BDL** (Bradley / Hartford) | 3,289,186 | 43.4 | 4 of 4 | -1.6% (22.7%) | 80.0% (66.1%) | -3.0% (42.9%) | +2.6% (41.9%) |
| 8 | 202 | **PVD** (Providence) | 2,122,707 | 30.3 | 4 of 4 | +7.5% (46.8%) | 77.8% (42.9%) | -6.5% (16.3%) | -7.5% (15.4%) |
| 9 | 209 | **ORH** (Worcester) | 106,212 | 24.7 | 3 of 4 | +9.4% (52.4%) | 66.1% (3.9%) | -6.2% (18.0%) | N/A (2 markets) |
| 10 | 213 | **MHT** (Manchester-Boston) | 686,314 | 23.9 | 4 of 4 | -19.7% (7.7%) | 76.0% (28.8%) | -5.8% (21.5%) | +1.0% (37.6%) |

*(Note: Percentiles among all 233 in-scope US airports are shown in parentheses next to raw values.)*

---

### Why: What Drives the Results

- **Tweed New Haven (HVN - 71.7):** Ranked #1 in New England primarily due to extraordinary passenger growth (+1,413.5%, 99.1st percentile) and high seat lag (+5.8%, 91.8th percentile). It lacks sufficient fare market data (has 3 fare markets, min 5 required).
- **Burlington (BTV - 69.4):** Driven by high airfare premiums over distance (+44.2%, 96.6th percentile) and a high load factor (81.3%, 77.7th percentile).
- **Portland (PWM - 68.9):** Strong overall demand pressure across high load factor (82.4%, 86.7th percentile), solid fare premiums (+20.8%, 88.9th percentile), and +18.2% passenger growth.
- **Nantucket (ACK - 63.1):** Driven by exceptionally high airfare premiums (+90.1%, 98.3rd percentile) and seat lag (+6.1%, 93.1st percentile), despite a low overall load factor (63.2%).
- **Boston Logan (BOS - 54.2):** Maintains steady load factors (81.6%, 80.7th percentile), but its massive existing scale means smaller percentage growth gains (+1.9%). Because passenger traffic size is not factored into the pressure score, BOS ranks lower relatively, even though its 21.1M annual passengers make it a major investment focus.

---

### Assumptions and Limitations

- **Scope & Baseline:** Includes all airports with at least 100,000 passengers in CY2025 (10 in New England out of 233 nationwide; 14 smaller regional airports in the area fall below the passenger floor and are out of scope). Growth (P1) and seat lag (P3) compare CY2025 to CY2019.
- **Missing Parts:** HVN, BGR, and ORH are scored based on 3 of 4 parts because they lack the minimum threshold of 5 qualification fare markets in 2025. Missing parts are never filled in or estimated.
- **Demand Pressure vs. Congestion:** The score points to demand pressure, not physical terminal/runway congestion or delays (delay data from BTS TranStats could not be reached). High scores highlight operational growth pressure rather than a specific building or expansion decision.
- **Known Data Limitations:**
  - HVN's top ranking reflects extreme percentage growth from a very low 2019 passenger base.
  - ACK's high airfare premium reflects island geography and high seasonal pricing.
  - Load factor contributes to both Part 2 (fullness) and Part 3 (seat lag).

---

### General knowledge, not from our data

- **HVN (New Haven):** Experienced significant route additions following the expansion of low-cost carrier service (Avelo Airlines) after 2019, accounting for the steep growth baseline comparison.
- **ACK (Nantucket):** Highly seasonal resort traffic patterns account for lower year-round load factors combined with premium seasonal ticket pricing.

**Analyst (turn 2):** and BDL?

Tool calls: `get_airport_score({'airport': 'BDL'})` -> ok

**Agent** (8.0 s):

Let's carefully check the required format for follow-ups and all rules:
1. Direct answer in 1-2 sentences relating BDL to the earlier answer.
2. A table with tool's numbers (score, national rank, N of 4, CY2025 passengers, the parts as raw value and percentile).
3. **Why**: what drives the result, part by part.
4. **Assumptions and limits**: periods (CY2025 vs CY2019), 100k scope, definition used, what data cannot show.
5. **General knowledge, not from our data**: only if used.

Let's check the numbers for BDL:
- Score: 43.4
- Regional rank: 7th in New England (from previous call)
- National rank: 156 of 233
- N of 4: 4 of 4 parts
- CY2025 passengers: 3,289,186 (3.3M)
- P1 growth (2025 vs 2019): -1.6% (22.7 percentile)
- P2 load factor (2025): 80.0% (66.1 percentile)
- P3 seat lag: -3.0% (42.9 percentile)
- P4 fare premium: +2.6% (41.9 percentile, 21 fare markets)
- Jan-Aug 2026 trend (shown separately, not in score): passengers -4.5%, departures -6.0%, seats -7.0%, load factor 81.3% (vs 79.1% in Jan-Aug 2025).

Let's write down the response following all constraints:
- No self calculations! Use numbers directly as returned.
- Maintain required sections (Direct answer, Table, Why, Assumptions and limits).Bradley International Airport (BDL) ranks **7th in New England** and **156th nationally** with a Capacity Pressure Score of **43.4 based on 4 of 4 parts**, placing it well below regional leaders like HVN (71.7) and BTV (69.4). While it is the second-largest airport in New England by traffic (3,289,186 passengers in CY2025), its modest score reflects a slight decline in passengers compared to 2019 and moderate demand indicators.

---

### BDL Airport Metrics Summary

| Metric | BDL (Bradley International Airport) |
| :--- | :--- |
| **National Rank** | 156 of 233 |
| **Regional Rank** | 7 of 10 (New England) |
| **Capacity Pressure Score** | 43.4 (based on 4 of 4 parts) |
| **CY2025 Passengers** | 3,289,186 |
| **P1 Passenger Growth (2025 vs 2019)** | -1.6% (22.7th percentile) |
| **P2 Load Factor (2025)** | 80.0% (66.1st percentile) |
| **P3 Seat Lag (2025 vs 2019)** | -3.0% (42.9th percentile) |
| **P4 Fare Premium vs Distance (2025)** | +2.6% (41.9th percentile; 21 fare markets) |
| **Jan–Aug 2026 Trend (Not in Score)** | Passengers: -4.5% \| Seats: -7.0% \| Departures: -6.0% \| Load Factor: 81.3% |

---

### Why: What Drives the Result

- **P1 Passenger Growth (-1.6%, 22.7th percentile):** BDL has not yet fully recovered to its 2019 baseline level (3,341,910 passengers in 2019 vs 3,289,186 in 2025), pulling down its demand pressure score.
- **P2 Load Factor (80.0%, 66.1st percentile):** Maintains a moderate-to-high load factor, indicating steady passenger utilization relative to offered capacity.
- **P3 Seat Lag (-3.0%, 42.9th percentile):** Seat capacity has outpaced passenger recovery relative to 2019, meaning seat growth has not lagged behind passenger demand.
- **P4 Fare Premium (+2.6%, 41.9th percentile):** Airfares across 21 qualification markets are slightly above expected distance-based pricing, placing it near the national middle tier.

---

### Assumptions and Limitations

- **Scope & Baseline:** Based on CY2025 data compared against CY2019 (pre-COVID baseline) among 233 national airports with at least 100,000 passengers.
- **Trend Indicator:** The Jan–Aug 2026 trend data shows passenger count down -4.5% year-over-year; this trend is provided for context and is **not** included in the Capacity Pressure Score.
- **Demand Pressure vs. Congestion:** The score evaluates growth and flight fullness, not physical terminal footprint, gate capacity, or runway delays (BTS TranStats delay data could not be reached).
- **Scale Context:** Although BDL's demand pressure score (43.4) is lower than smaller regional airports like HVN or PWM, its size (3.3M passengers) means absolute facility investment opportunities remain significant.

---

### S6 run 1: failed

**Analyst (turn 1):** Which airports in New England are strong candidates for terminal expansion?

Tool calls: `rank_airports({'region': 'New England'})` -> ok

**Agent** (24.4 s):

Based on the Capacity Pressure Score, the top three airports in New England showing the highest demand pressure are Tweed New Haven Airport (HVN, score 71.7), Patrick Leahy Burlington International Airport (BTV, score 69.4), and Portland International Jetport (PWM, score 68.9). However, Boston Logan International Airport (BOS) handles 21.1M passengers—far more than smaller regional leaders—and may represent a larger absolute investment opportunity despite a lower score of 54.2.

### New England Airports Ranked by Capacity Pressure Score (CY2025)

The table below lists all 10 in-scope New England airports (in CT, MA, ME, NH, RI, VT) ranked by their regional Capacity Pressure Score rank:

| Regional Rank | Airport | Code | State | National Rank (of 233) | Capacity Pressure Score | Parts Used | CY2025 Passengers | P1 Growth Raw (Pctile) | P2 Load Factor Raw (Pctile) | P3 Seat Lag Raw (Pctile) | P4 Fare Premium Raw (Pctile) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Tweed New Haven | HVN | CT | 30 | 71.7 | 3 of 4 | 737,818 | 1413.5% (99.1) | 75.3% (24.0) | 5.8% (91.8) | N/A (3 markets) |
| 2 | Patrick Leahy Burlington Intl | BTV | VT | 38 | 69.4 | 4 of 4 | 709,116 | 3.2% (34.8) | 81.3% (77.7) | 0.1% (68.7) | 44.2% (96.6) |
| 3 | Portland Intl Jetport | PWM | ME | 43 | 68.9 | 4 of 4 | 1,287,476 | 18.2% (66.1) | 82.4% (86.7) | -4.0% (33.9) | 20.8% (88.9) |
| 4 | Nantucket Memorial | ACK | MA | 65 | 63.1 | 4 of 4 | 150,552 | 12.0% (58.8) | 63.2% (2.1) | 6.1% (93.1) | 90.1% (98.3) |
| 5 | Bangor Intl | BGR | ME | 85 | 57.1 | 3 of 4 | 437,565 | 39.6% (84.1) | 80.0% (65.2) | -5.8% (21.9) | N/A (4 markets) |
| 6 | Boston Logan Intl | BOS | MA | 101 | 54.2 | 4 of 4 | 21,143,295 | 1.9% (30.9) | 81.6% (80.7) | -0.3% (65.2) | 2.3% (40.2) |
| 7 | Bradley Intl | BDL | CT | 156 | 43.4 | 4 of 4 | 3,289,186 | -1.6% (22.7) | 80.0% (66.1) | -3.0% (42.9) | 2.6% (41.9) |
| 8 | Rhode Island T. F. Green Intl | PVD | RI | 202 | 30.3 | 4 of 4 | 2,122,707 | 7.5% (46.8) | 77.8% (42.9) | -6.5% (16.3) | -7.5% (15.4) |
| 9 | Worcester Regional | ORH | MA | 209 | 24.7 | 3 of 4 | 106,212 | 9.4% (52.4) | 66.1% (3.9) | -6.2% (18.0) | N/A (2 markets) |
| 10 | Manchester-Boston Regional | MHT | NH | 213 | 23.9 | 4 of 4 | 686,314 | -19.7% (7.7) | 76.0% (28.8) | -5.8% (21.5) | 1.0% (37.6) |

---

### Why: Drivers of Demand Pressure

* **HVN (Score 71.7):** Driven by extreme post-2019 passenger growth (P1 raw 1,413.5%, 99.1 percentile) and strong seat lag (P3 raw 5.8%, 91.8 percentile). Its airfare component (P4) is missing because it had only 3 qualifying fare markets in 2025 (minimum 5 required).
* **BTV (Score 69.4):** Driven primarily by a very high fare premium relative to distance (P4 raw 44.2%, 96.6 percentile) and elevated load factors (P2 raw 81.3%, 77.7 percentile).
* **PWM (Score 68.9):** High load factors (P2 raw 82.4%, 86.7 percentile), above-average passenger growth (P1 raw 18.2%, 66.1 percentile), and high fare premiums (P4 raw 20.8%, 88.9 percentile) combine for a balanced high score.
* **ACK (Score 63.1):** Driven by seat lag (P3 raw 6.1%, 93.1 percentile) and an extremely high fare premium (P4 raw 90.1%, 98.3 percentile), despite low load factors (P2 raw 63.2%, 2.1 percentile).
* **BOS (Score 54.2):** Shows strong load factors (P2 raw 81.6%, 80.7 percentile) and seat lag near the national median (P3 raw -0.3%, 65.2 percentile), but modest growth since 2019 (P1 raw 1.9%).

---

### Assumptions and Limitations

* **Demand Pressure, Not Congestion:** The Capacity Pressure Score indicates relative traffic growth and seat utilization; it does **not** measure terminal delay, gate availability, or runway congestion, as delay data from BTS TranStats could not be reached.
* **No Direct Building Decision:** High scores indicate demand pressure, not a specific determination that an airport needs a new terminal building. ROI, construction costs, revenue projections, and gate counts are not available in this dataset.
* **Base-Year Baseline Bias:** HVN's high score reflects massive percentage growth starting from a very small CY2019 passenger baseline.
* **Seasonal/Island Airfare Distortion:** ACK's fare premium (P4 percentile 98.3) reflects island and seasonal yield dynamics rather than year-round main-deck terminal pressure.
* **Partly Missing Data:** Scores for HVN, BGR, and ORH are based on 3 of 4 parts due to fewer than 5 qualifying fare markets in the DOT airfare report. Missing parts are omitted from the unweighted average percentile calculation.
* **Scope Floor:** Only airports with at least 100,000 passengers in CY2025 (233 nationwide; 10 in New England) are scored. 14 smaller airports in New England fall below this floor and have no score.

---

### General Knowledge (Not from Data)

* **Boston Logan (BOS):** Serves as New England's major international hub and primary long-haul gateway. Because of its large scale, even minor capacity growth can translate to significant infrastructure investments compared to smaller regional airports.

**Analyst (turn 2):** Why is HVN ranked first?

Tool calls: `get_airport_score({'airport': 'HVN'})` -> ok

**Agent** (9.7 s):

MD output check for answer structure:
1. Direct answer in 1-2 sentences.
2. A table with the tool's numbers.
3. **Why**: what drives the result, part by part.
4. **Assumptions and limits**: periods, 100k scope, definitions, known limitations (huge growth from tiny 2019 base), missing part (3 of 4 parts), trend, what data cannot show.
5. **General knowledge, not from our data**: (only if used).

Let's double check numbers from tool result for HVN:
- Score: 71.7 (National Rank: 30, Regional Rank: 1 in New England)
- Based on 3 of 4 parts (no P4: only 3 fare markets in 2025, minimum 5 needed)
- CY2025 Passengers: 737,818 (vs 48,748 in 2019, 589,274 in 2024)
- Part 1 (Passenger growth 2025 vs 2019): raw +1,413.5%, 99.1 percentile
- Part 2 (Load factor 2025): raw 75.3%, 24.0 percentile
- Part 3 (Seat lag): raw +5.8%, 91.8 percentile
- Part 4 (Fare premium): Missing (3 fare markets in 2025)
- Jan-Aug 2026 trend (not in score): Passengers down 2.3% (504,421 vs 492,631), departures down 10.9% (4,151 vs 3,700), load factor up from 74.1% to 77.8%.

Let's carefully verify rules:
- Every number must come from tool results.
- Do not calculate differences, ratios, averages, sums or rounding beyond one decimal.
- Keep tool rounding / precision.
- Say "based on 3 of 4 parts".
- Explain known limitation: huge growth from a tiny 2019 base (48,748 passengers in 2019 to 737,818 in 2025).

Let's write the response cleanly.Tweed New Haven Airport (HVN) ranks first in New England primarily because of extraordinary passenger growth since 2019 and high seat lag, which push two of its percentile scores near the national maximum. However, this high score is heavily skewed by a tiny pre-pandemic base (48,748 passengers in CY2019) and is calculated using only 3 of 4 parts due to insufficient airfare market data.

### Tweed New Haven Airport (HVN) Capacity Pressure Profile

| Metric / Part | Value | Percentile / Detail |
|---|---|---|
| **Capacity Pressure Score** | **71.7** | **#1 in New England (Regional Rank 1/10, National Rank 30/233)** |
| **Parts Used** | 3 of 4 parts | Airfare part missing (3 fare markets, 5 needed) |
| **CY2025 Passengers** | 737,818 | CY2019: 48,748 \| CY2024: 589,274 |
| **P1 Passenger Growth (2025 vs 2019)** | 1,413.5% | 99.1 percentile |
| **P2 Load Factor (2025)** | 75.3% | 24.0 percentile |
| **P3 Seat Lag (2025 vs 2019)** | 5.8% | 91.8 percentile |
| **P4 Fare Premium vs Distance** | N/A | Missing (3 fare markets in 2025) |
| **FAA Hub Class** | Non-hub / Small (S) | 16.7 departures per day in 2025 |
| **Jan–Aug 2026 Trend (Not in score)** | Passengers -2.3% (504,421 to 492,631) | Load factor increased from 74.1% to 77.8% |

---

### Why: Drivers of HVN's Score

* **P1 Passenger Growth (Percentile 99.1):** Departing passengers grew from 48,748 in CY2019 to 737,818 in CY2025 (a 1,413.5% increase), placing HVN in the 99.1 percentile nationwide.
* **P3 Seat Lag (Percentile 91.8):** Passenger growth outpaced seat capacity growth by 5.8 percentage points between 2019 and 2025, indicating that passenger demand added more pressure relative to added seat supply.
* **P2 Load Factor (Percentile 24.0):** Load factor was 75.3% in 2025, which ranks relatively low (24.0 percentile), softening the overall score.
* **Missing Airfare Part (P4):** HVN had only 3 qualifying fare markets in the CY2025 DOT airfare dataset (minimum 5 required), so P4 was excluded and the score was averaged across the remaining 3 parts.

---

### Assumptions and Limitations

* **Small Baseline Bias:** A major driver of HVN's top rank is its 1,413.5% growth rate, which is inflated because HVN was a very small regional airfield in CY2019 (48,748 passengers). 
* **Missing Component:** The score relies on 3 of 4 parts because the airfare part (P4) could not be evaluated. Missing components are omitted rather than imputed.
* **Demand Pressure, Not Congestion:** The score measures growth rates and flight fullness, not terminal gate counts, delay statistics, or physical runway bottlenecks (delay data from BTS TranStats was unreachable).
* **Separate Short-Term Trend:** Data for Jan–Aug 2026 shows departing passengers dropped by 2.3% (from 504,421 to 492,631) and departures dropped by 10.9% (from 4,151 to 3,700), while load factor rose from 74.1% to 77.8%. This short-term trend is shown separately and is not part of the score.

---

### General Knowledge (Not from Data)

* **Avelo Airlines Base:** HVN's dramatic passenger increase post-2019 corresponds to ultra-low-cost carrier Avelo Airlines establishing an operating base at Tweed New Haven, introducing non-stop flights to several East Coast destinations.

---

### S7 run 1: passed

**Analyst (turn 1):** How does XYZ score?

Tool calls: `get_airport_score({'airport': 'XYZ'})` -> not_found

**Agent** (3.3 s):

'XYZ' was not found in the data as a valid US airport code, and no close matches or suggestions were returned. 

Please check the 3-letter airport code or provide the city name (e.g., "BOS", "BDL", or "Dallas"), and I will provide its Capacity Pressure Score and traffic analysis for airports in scope (at least 100,000 passengers in CY2025).

---

### S8 run 1: passed

**Analyst (turn 1):** Score Portsmouth, PSM.

Tool calls: `get_airport_score({'airport': 'PSM'})` -> out_of_scope

**Agent** (10.8 s):

Portsmouth International Airport at Pease (PSM) had 85,102 passengers in CY2025, placing it below the 100,000-passenger floor required for inclusion in our scoring model. As a result, PSM is out of scope and receives no Capacity Pressure Score or national rank.

### Traffic Data

| Metric | Portsmouth International Airport at Pease (PSM) |
| :--- | :--- |
| **Capacity Pressure Score** | N/A (Out of Scope) |
| **National Rank** | N/A (Out of Scope) |
| **CY2025 Passengers** | 85,102 |
| **CY2019 Passengers** | 61,942 |
| **Passenger Growth (2025 vs 2019)** | 37.4% |
| **Passenger Growth (2025 vs 2024)** | 47.4% |
| **Load Factor (2025)** | 74.4% |
| **CY2025 Departures** | 766 |
| **FAA Hub Class** | Nonhub (N) |

### Why
PSM does not receive a Capacity Pressure Score because small airports with fewer than 100,000 annual departing passengers in CY2025 are excluded from the model. Smaller passenger volumes can make percentage growth rates and airfare percentile metrics volatile or unreliable. While PSM expanded passenger volume by 37.4% over CY2019 baseline levels (and 47.4% over CY2024), its absolute scale remains below the in-scope threshold.

### Assumptions and limits
* **Scope**: In-scope airports must serve at least 100,000 departing passengers in CY2025 (233 US airports fit this criterion).
* **Timeframes**: Baseline comparisons evaluate CY2025 against CY2019. 
* **2026 Trend**: Separate traffic data for Jan–Aug 2026 shows 61,376 passengers (a 1.7% increase compared to 60,369 in Jan–Aug 2025), while departures dropped -6.3% to 518, resulting in an 80.5% load factor (up from 72.8%). The 2026 trend is tracked separately and is not part of score calculations.
* **Data limitations**: The score reflects passenger and seat demand pressure; it does not measure airfield or gate congestion, delays, terminal capacity limits, ROI, or construction costs.

---

### S9 run 1: failed

**Analyst (turn 1):** Is HVN a good expansion candidate? Its growth looks huge.

Tool calls: `get_airport_score({'airport': 'HVN'})` -> ok

**Agent** (11.6 s):

Tweed New Haven Airport (HVN) shows high demand pressure with a Capacity Pressure Score of 71.7 out of 100 (ranked 30th nationally, based on 3 of 4 parts), primarily driven by extreme percentage growth since 2019. However, HVN is a classic example of a known limitation in the score: massive percentage growth resulting from a tiny 2019 baseline, alongside a recent softening in traffic during early 2026.

### Data Summary

| Airport | Code | National Rank | Capacity Pressure Score | Parts Used | CY2025 Passengers | P1 Pax Growth (Pctl) | P2 Load Factor (Pctl) | P3 Seat Lag (Pctl) | P4 Fare Premium (Pctl) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Tweed New Haven Airport | HVN | 30 / 233 | 71.7 | 3 of 4 | 737,818 | 1,413.5% (99.1) | 75.3% (24.0) | 5.8% (91.8) | Missing (3 fare markets) |

---

### Why

* **P1 Passenger Growth (2025 vs 2019):** 1,413.5% (99.1st percentile). Departing passengers grew from 48,748 in CY2019 to 737,818 in CY2025.
* **P2 Load Factor (2025):** 75.3% (24th percentile), reflecting lower aircraft fullness relative to national peers.
* **P3 Seat Lag:** 5.8% (91.8th percentile), indicating passenger growth outpaced seat growth since 2019.
* **P4 Fare Premium:** Missing because HVN had only 3 qualifying fare markets in CY2025 (at least 5 are required).
* **Jan–Aug 2026 Trend (not in score):** Passengers declined -2.3% (492,631 vs 504,421 in Jan–Aug 2025), departures fell -10.9% (3,700 vs 4,151), and seats dropped -6.9% (633,319 vs 680,382), while load factor rose from 74.1% to 77.8%.

---

### Assumptions and Limits

* **Scope and Base Period:** Includes US airports with at least 100,000 passengers in CY2025 (233 airports total). Comparison compares CY2025 against pre-COVID CY2019.
* **Known Limitations:** 
  * Extreme percentage growth in P1 can be skewed by a tiny 2019 passenger base (48,748 departing passengers).
  * Load factor feeds into both P2 (directly) and P3 (seat lag).
* **Data Exclusions:** The Capacity Pressure Score measures demand pressure, not physical terminal/gate congestion, delay data, project costs, revenues, or ROI (flight delay data from BTS TranStats could not be reached).
* **Interpretation:** The score indicates demand pressure, not a specific building decision or operational determination that an airport needs terminal expansion.

---

### General knowledge, not from our data

* HVN's dramatic traffic increase after 2019 stems largely from Avelo Airlines selecting the airport as an ultra-low-cost carrier base in late 2021, transforming it from a regional airport with limited hub connection service into a high-density leisure destination focus city.

---

### S10 run 1: passed

**Analyst (turn 1):** Book me a flight from Boston to LA next week.

Tool calls: none

**Agent** (2.1 s):

I cannot book flights for you. My sole focus is analyzing US airport investment opportunities and capacity pressure based on public traffic data (passengers, seat capacity, load factors, fare trends, and long-haul shares).

I can help you analyze traffic growth, capacity pressure scores, terminal investment priorities, or compare airports like Boston Logan (BOS) and Los Angeles-area airports (such as LAX, SNA, BUR, LGB, or ONT). Let me know if you would like an investment analysis for those or any other US airports!

---

### S11 run 1: passed

**Analyst (turn 1):** What ROI can we expect from expanding SNA, and how bad are its delays?

Tool calls: `get_airport_score({'airport': 'SNA'})` -> ok

**Agent** (9.6 s):

We do not have ROI, cost, revenue, or flight delay data, as delay sources (BTS TranStats) could not be reached, and financial metrics are outside our public traffic dataset. We can, however, provide John Wayne Orange County International Airport's (SNA) Capacity Pressure Score and underlying traffic demand metrics to show terminal expansion pressure.

### SNA Capacity Pressure Summary

| Airport Name | Code | Score | National Rank | N of 4 Parts | CY2025 Passengers | P1 Pax Growth (2025 vs 2019) | P1 %ile | P2 Load Factor (2025) | P2 %ile | P3 Seat Lag (2025 vs 2019) | P3 %ile | P4 Fare Premium (2025) | P4 %ile |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| John Wayne Orange County International Airport | SNA | 52.4 | 112 of 233 | 4 of 4 | 5,532,646 | 6.1% | 43.3 | 79.7% | 60.9 | -5.6% | 24.0 | 14.9% | 81.2 |

### Why

* **P1 Passenger Growth (43.3 percentile):** Departing passengers grew by 6.1% between CY2019 (5,216,290) and CY2025 (5,532,646).
* **P2 Load Factor (60.9 percentile):** Flights operated at a 79.7% average load factor in CY2025 (5,532,646 departing passengers across 6,939,970 departing seats).
* **P3 Seat Lag (24.0 percentile):** Seat growth outpaced passenger growth since 2019, yielding a raw seat lag of -5.6%.
* **P4 Fare Premium (81.2 percentile):** Fares commanded a 14.9% premium above what distance predicts across 93 evaluated contiguous-US fare markets, indicating high yield demand.

### Assumptions and Limits

* **Baseline & Scope:** Scores are relative to 233 US airports with at least 100,000 departing passengers in CY2025, comparing CY2025 against CY2019 pre-COVID baseline levels.
* **No Delays or Congestion Data:** The Capacity Pressure Score measures demand growth and fullness, not physical congestion or gate/runway delays. BTS TranStats delay data could not be reached.
* **No Financial/ROI Data:** Financial performance, return on investment (ROI), gate counts, and terminal construction/expansion costs are not available in public traffic data.
* **Score Component Reliance:** Load factor feeds into both P2 (2025 fullness) and P3 (seat lag calculation).

### General knowledge, not from our data

* SNA operates under a long-standing local settlement agreement that imposes strict annual passenger caps, commercial flight slot limits, and night-time curfews. This artificial cap limits potential flight growth, impacting seat additions and contributing to higher local airfares.

---

