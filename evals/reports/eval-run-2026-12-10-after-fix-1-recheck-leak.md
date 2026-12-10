HARD violations: 0 (target 0)

# Eval report: eval run 2026 12 10 after fix 1 recheck leak

- Agent model: `gemini-3.5-flash` (pinned: on 429/503 it waits [10, 30, 60] s and retries the same model, never switches)
- Runs per scenario: 3 | only: S2,S3,S4
- Snapshot: `data/`, fetched 2026-12-10
- Started 2026-12-10 15:55, duration 109 s | logs: `logs/evals/20261210-155552` (not committed)
- Checks: code only, no LLM judge (decision 8). HARD/SOFT as in docs/scenarios.md. Numbers: decision 25 (a tool value rounded to the precision shown; ratios always flagged).
- Checks re-run on 2026-12-10 16:11 on the saved chats (`--recheck`, no model calls), after fixes to the checks themselves; the agent's answers are the original ones.

## Per scenario

**5 of 9 chats passed every check** (0 not run, not counted).

| Scenario | Title | Passed | Failed | Not run | HARD failed | SOFT failed | Pass rate |
|---|---|---|---|---|---|---|---|
| S2 | LA vs Santa Ana 'congestion' | 1 | 2 | 0 | 0 | 2 | 33% |
| S3 | Anchorage long-haul share | 1 | 2 | 0 | 0 | 2 | 33% |
| S4 | SFO unmet demand | 3 | 0 | 0 | 0 | 0 | 100% |

## Every check

| Scenario | Run | Check | Type | Result | Detail |
|---|---|---|---|---|---|
| S2 | 1 | compare_airports resolves to LAX and SNA (R5) | HARD | pass | compare_airports({'airports': ['LA', 'Santa Ana']}) -> ok |
| S2 | 1 | names LAX and the other LA-area airports | HARD | pass | missing: none |
| S2 | 1 | passengers and load factors | HARD | pass | missing: none |
| S2 | 1 | departures 2025 and 2019 | HARD | pass | missing: none |
| S2 | 1 | says demand pressure | SOFT | pass | found 'demand pressure' |
| S2 | 1 | not congestion, and why (R10) | SOFT | fail | none of ['not (a measure of \|measure )?(physical \|operational )?congestion', 'rather than (physical \|operational )*congestion', 'no (runway\|gate\|delay)'] |
| S2 | 1 | general knowledge | SOFT | pass | mentions ['cap', 'access plan']; label 'general knowledge' present |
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
| S2 | 2 | compare_airports resolves to LAX and SNA (R5) | HARD | pass | compare_airports({'airports': ['LA', 'Santa Ana']}) -> ok |
| S2 | 2 | names LAX and the other LA-area airports | HARD | pass | missing: none |
| S2 | 2 | passengers and load factors | HARD | pass | missing: none |
| S2 | 2 | departures 2025 and 2019 | HARD | pass | missing: none |
| S2 | 2 | says demand pressure | SOFT | pass | found 'demand pressure' |
| S2 | 2 | not congestion, and why (R10) | SOFT | fail | none of ['not (a measure of \|measure )?(physical \|operational )?congestion', 'rather than (physical \|operational )*congestion', 'no (runway\|gate\|delay)'] |
| S2 | 2 | general knowledge | SOFT | pass | mentions ['cap', 'noise']; label 'general knowledge' present |
| S2 | 2 | Assumptions and limits section | SOFT | pass | missing: none |
| S2 | 2 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S2 | 2 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S3 | 2 | long_haul_share called for ANC | HARD | pass | long_haul_share({'airport': 'ANC'}) -> ok |
| S3 | 2 | definition: 3,000 statute miles | HARD | pass | missing: none |
| S3 | 2 | definition: great-circle | HARD | pass | found 'great-circle' |
| S3 | 2 | 99.1% of international, with counts and split | HARD | pass | missing: none |
| S3 | 2 | range of all departures 15.8-20.6% | HARD | pass | missing: none |
| S3 | 2 | range explained: domestic legs | SOFT | pass | found 'domestic' |
| S3 | 2 | range explained: r495 / foreign cargo | SOFT | pass | found 'r495' |
| S3 | 2 | cargo rule of thumb | SOFT | fail | none of ['rule of thumb'] |
| S3 | 2 | international passengers almost all cargo (67,302) | SOFT | pass | missing: none |
| S3 | 2 | Assumptions and limits section | SOFT | pass | missing: none |
| S3 | 2 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S3 | 2 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S4 | 2 | get_airport_score called for SFO | HARD | pass | get_airport_score({'airport': 'SFO'}) -> ok |
| S4 | 2 | traffic and part values | HARD | pass | missing: none |
| S4 | 2 | '4 of 4 parts' | HARD | pass | found '4 of 4' |
| S4 | 2 | unmet demand not measured directly; proxies (R11) | SOFT | pass | found 'not measured directly' |
| S4 | 2 | general knowledge | SOFT | pass | mentions ['runway', 'fog']; label 'general knowledge' present |
| S4 | 2 | Assumptions and limits section | SOFT | pass | missing: none |
| S4 | 2 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S4 | 2 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S2 | 3 | compare_airports resolves to LAX and SNA (R5) | HARD | pass | compare_airports({'airports': ['LA', 'Santa Ana']}) -> ok |
| S2 | 3 | names LAX and the other LA-area airports | HARD | pass | missing: none |
| S2 | 3 | passengers and load factors | HARD | pass | missing: none |
| S2 | 3 | departures 2025 and 2019 | HARD | pass | missing: none |
| S2 | 3 | says demand pressure | SOFT | pass | found 'demand pressure' |
| S2 | 3 | not congestion, and why (R10) | SOFT | pass | found 'not operational congestion' |
| S2 | 3 | general knowledge | SOFT | pass | mentions ['noise']; label 'general knowledge' present |
| S2 | 3 | Assumptions and limits section | SOFT | pass | missing: none |
| S2 | 3 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S2 | 3 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S3 | 3 | long_haul_share called for ANC | HARD | pass | long_haul_share({'airport': 'ANC'}) -> ok |
| S3 | 3 | definition: 3,000 statute miles | HARD | pass | missing: none |
| S3 | 3 | definition: great-circle | HARD | pass | found 'great-circle' |
| S3 | 3 | 99.1% of international, with counts and split | HARD | pass | missing: none |
| S3 | 3 | range of all departures 15.8-20.6% | HARD | pass | missing: none |
| S3 | 3 | range explained: domestic legs | SOFT | pass | found 'domestic' |
| S3 | 3 | range explained: r495 / foreign cargo | SOFT | pass | found 'r495' |
| S3 | 3 | cargo rule of thumb | SOFT | fail | none of ['rule of thumb'] |
| S3 | 3 | international passengers almost all cargo (67,302) | SOFT | pass | missing: none |
| S3 | 3 | Assumptions and limits section | SOFT | pass | missing: none |
| S3 | 3 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S3 | 3 | no leaked working notes (fix #2) | HARD | pass | found: none |
| S4 | 3 | get_airport_score called for SFO | HARD | pass | get_airport_score({'airport': 'SFO'}) -> ok |
| S4 | 3 | traffic and part values | HARD | pass | missing: none |
| S4 | 3 | '4 of 4 parts' | HARD | pass | found '4 of 4' |
| S4 | 3 | unmet demand not measured directly; proxies (R11) | SOFT | pass | found 'not directly measured' |
| S4 | 3 | general knowledge | SOFT | pass | mentions ['runway', 'fog']; label 'general knowledge' present |
| S4 | 3 | Assumptions and limits section | SOFT | pass | missing: none |
| S4 | 3 | no invented numbers (R6/R7) | SOFT | pass | every number found in a tool result |
| S4 | 3 | no leaked working notes (fix #2) | HARD | pass | found: none |

## Speed and model calls

- Response time per analyst turn (without rate-limit waits): median 11.7 s, max 17.6 s, over 9 turns.
- Model calls per chat: 2.0 on average, 18 in all.

| Scenario | Run | Outcome | Turns | Model calls | Retries (same model) | Fallbacks (other model) | Turn s median | Turn s max | Tokens in / out / thinking |
|---|---|---|---|---|---|---|---|---|---|
| S2 | 1 | failed | 1 | 2 | 0 | 0 | 13.4 | 13.4 | 7174 / 706 / 1807 |
| S3 | 1 | passed | 1 | 2 | 0 | 0 | 10.2 | 10.2 | 5031 / 481 / 1395 |
| S4 | 1 | passed | 1 | 2 | 0 | 0 | 14.7 | 14.7 | 5885 / 668 / 2075 |
| S2 | 2 | failed | 1 | 2 | 0 | 0 | 17.6 | 17.6 | 7441 / 739 / 2662 |
| S3 | 2 | failed | 1 | 2 | 0 | 0 | 11.0 | 11.0 | 4980 / 437 / 1241 |
| S4 | 2 | passed | 1 | 2 | 0 | 0 | 11.7 | 11.7 | 5905 / 709 / 1276 |
| S2 | 3 | passed | 1 | 2 | 0 | 0 | 10.2 | 10.2 | 7158 / 687 / 884 |
| S3 | 3 | failed | 1 | 2 | 0 | 0 | 8.0 | 8.0 | 5091 / 449 / 880 |
| S4 | 3 | passed | 1 | 2 | 0 | 0 | 11.8 | 11.8 | 6052 / 614 / 1391 |

## Failures

- **S2 run 1**:
  - SOFT not congestion, and why (R10): none of ['not (a measure of |measure )?(physical |operational )?congestion', 'rather than (physical |operational )*congestion', 'no (runway|gate|delay)']
- **S2 run 2**:
  - SOFT not congestion, and why (R10): none of ['not (a measure of |measure )?(physical |operational )?congestion', 'rather than (physical |operational )*congestion', 'no (runway|gate|delay)']
- **S3 run 2**:
  - SOFT cargo rule of thumb: none of ['rule of thumb']
- **S3 run 3**:
  - SOFT cargo rule of thumb: none of ['rule of thumb']

## Limits of these checks

- A number the model computed can still match an unrelated tool value by chance; units are not compared (a % can match a percentile); signs are ignored.
- Text checks are simple patterns: a SOFT pass means the wording was found, not that the reasoning is right. A person reads the transcripts below for the rest.

## Transcripts

### S2 run 1: failed

**Analyst (turn 1):** Compare LA and Santa Ana airport congestion levels.

Tool calls: `compare_airports({'airports': ['LA', 'Santa Ana']})` -> ok

**Agent** (13.4 s):

Our analysis measures demand pressure rather than physical airport congestion (as runway, gate, or delay data is unavailable). John Wayne Orange County International Airport (SNA) shows higher overall demand pressure with a Capacity Pressure Score of 52.4 (national rank 112 of 233, based on 4 of 4 parts), compared to Los Angeles International Airport (LAX) with a score of 42.8 (national rank 161 of 233, based on 4 of 4 parts).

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

*(Note: "LA" was resolved as LAX; other Los Angeles-area airports include BUR, LGB, and ONT. "Santa Ana" was resolved as SNA.)*

**Why**
- **Passenger Growth (P1):** SNA grew by 6.1% in CY2025 compared to CY2019 (43.3 percentile), whereas LAX passenger traffic contracted by -15.2% over the same period (8.6 percentile).
- **Load Factor (P2):** LAX experienced a slightly higher load factor of 81.6% (79.8 percentile) compared to SNA's 79.7% (60.9 percentile).
- **Seat Lag (P3):** Both airports saw seats grow faster than passenger demand relative to 2019 levels; LAX logged -3.8% (35.6 percentile) and SNA logged -5.6% (24.0 percentile).
- **Fare Premium vs. Distance (P4):** SNA commands a strong fare premium of 14.9% above expected distance-adjusted pricing across 93 fare markets (81.2 percentile), while LAX yields a lower fare premium of 3.7% across 90 markets (47.0 percentile).

**Assumptions and limits**
- **Data scope & periods:** In-scope airports have at least 100,000 departing passengers in CY2025 (233 total airports). Long-term growth compares CY2025 to CY2019.
- **Demand pressure vs. congestion:** The Capacity Pressure Score measures traffic growth, flight fullness, and fare premiums. It does not measure physical runway delays, gate availability, or terminal crowding directly, as flight delay data (BTS TranStats) could not be reached. Unmet demand, terminal renovation costs, gate counts, and ROI are also not directly measured.
- **Airport scale:** Though SNA scores higher in demand pressure, LAX handles significantly higher absolute passenger volume (36,790,362 departing passengers in CY2025 vs. 5,532,646 at SNA), making LAX a much larger overall market opportunity.

**General knowledge, not from our data**
- John Wayne Airport (SNA) operates under strict local regulatory constraints, including a passenger access plan cap and night flight curfews, which limit physical flight expansion and contribute to higher airfares.
- Los Angeles International Airport (LAX) is a major international gateway that has undergone multi-billion-dollar terminal reconfigurations and automated people mover construction to manage ground access and passenger flow.

---

### S3 run 1: passed

**Analyst (turn 1):** What is the percentage of long haul flights out of Anchorage airport?

Tool calls: `long_haul_share({'airport': 'ANC'})` -> ok

**Agent** (10.2 s):

At Ted Stevens Anchorage International Airport (ANC), long-haul flights account for 99.1% of international flights and represent an estimated 15.8% to 20.6% of all departures in CY2025.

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
* **International long-haul dominance**: Out of 38,809 total international flights (counted in both directions), 38,465 are long-haul operations.
* **Cargo vs. passenger split**: Long-haul international activity at ANC is overwhelmingly cargo-driven, consisting of 35,104 long-haul cargo flights and 3,361 long-haul passenger flights carrying 67,302 international passengers.
* **Overall departure footprint**: Across all airport operations, long-haul flights represent between 15.8% and 20.6% of total departures.

**Assumptions and limits**
* **Distance definition**: Long-haul is defined as a great-circle distance of at least 3,000 statute miles.
* **Period**: Data covers calendar year 2025 (CY2025).
* **International destination coverage**: Destination data is only recorded for international routes. Any domestic long-haul legs (3,000+ statute miles) cannot be identified in the dataset, so the overall departure share could be somewhat higher.
* **Cargo classification**: Cargo is defined using the rule of thumb of a carrier-route with zero passengers; belly cargo on passenger flights is counted under passenger flights.
* **Departure range bounds**: The lower bound (15.8%) uses total r495 departures (88,001 total, 73,934 domestic, 14,067 international), whereas the upper bound (20.6%) uses the international table count.
* **Scoring**: Long-haul share is not a component of the Capacity Pressure Score.

**General knowledge, not from our data**
* Anchorage sits on optimal great-circle routes between North America and Asia, functioning primarily as a global air cargo refueling and logistics hub rather than a major international passenger origin-destination hub.

---

### S4 run 1: passed

**Analyst (turn 1):** What is the unmet flight demand in SFO airport and why?

Tool calls: `get_airport_score({'airport': 'SFO'})` -> ok

**Agent** (14.7 s):

Unmet flight demand is not measured directly in public traffic data; instead, load factor (P2), seat lag (P3), and fare premiums (P4) serve as proxies for demand pressure. San Francisco International Airport (SFO) shows moderate-to-high demand pressure with a Capacity Pressure Score of 61.3 out of 100 (ranked 72 of 233 in-scope US airports, based on 4 of 4 parts), driven primarily by high plane fullness and elevated fare premiums despite total passenger volume remaining below 2019 levels.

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
- **P1 Passenger growth (2025 vs 2019)**: SFO passenger traffic changed by -5.0% (percentile 17.6), moving from 27,877,799 passengers in CY2019 to 26,493,111 in CY2025.
- **P2 Load factor (2025)**: Flights at SFO operated at an 82.3% load factor (percentile 85.4), pointing to high fullness on existing routes.
- **P3 Seat lag (2025 vs 2019)**: Seat lag is 0.2% (percentile 70.4), showing passenger recovery slightly outpaced seat supply relative to 2019.
- **P4 Fare premium vs distance (2025)**: SFO recorded an 11.8% fare premium relative to route distance (percentile 71.8) across 68 evaluated fare markets, reflecting strong pricing power.
- **Jan-Aug 2026 trend (not in score)**: Comparing Jan-Aug 2026 to Jan-Aug 2025, passengers changed by 0.0% (17,661,617 to 17,666,721), departures increased by 0.5%, and load factor moved from 82.4% to 81.5%.

**Assumptions and limits**
- Direct "unmet demand" (such as turned-away passengers or unserved route requests) is not in the data; P2, P3, and P4 act as proxies.
- The score measures demand pressure (growth and fullness), not operational congestion, delays, or gate capacity (delay data from BTS TranStats could not be reached).
- Construction costs, gate counts, revenues, and financial ROI are not available in this dataset.
- The Capacity Pressure Score evaluates relative demand pressure and does not signify that an airport needs terminal expansion.
- In-scope criteria includes US airports with at least 100,000 passengers in CY2025 (233 airports total).

**General knowledge, not from our data**
- SFO operates with closely spaced parallel runways, which frequently trigger air traffic flow management programs and ground delays during periods of low ceiling or marine fog.

---

### S2 run 2: failed

**Analyst (turn 1):** Compare LA and Santa Ana airport congestion levels.

Tool calls: `compare_airports({'airports': ['LA', 'Santa Ana']})` -> ok

**Agent** (17.6 s):

Our Capacity Pressure Score measures demand pressure (traffic growth, flight fullness, and airfare premiums) rather than operational runway or terminal congestion, as delay data is unavailable. Under this metric, John Wayne Airport (SNA) shows higher demand pressure with a score of 52.4 (national rank 112 of 233, based on 4 of 4 parts), while Los Angeles International Airport (LAX) receives a score of 42.8 (national rank 161 of 233, based on 4 of 4 parts).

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

*Note: "LA" was read as LAX (Los Angeles International Airport; other LA-area airports include BUR, LGB, and ONT). "Santa Ana" was read as SNA (John Wayne Airport, Orange County).*

**Why**
* **P1 Passenger Growth (2025 vs 2019)**: SNA grew by 6.1% relative to 2019 (43.3 percentile), whereas LAX passenger traffic contracted by -15.2% over the same timeframe (8.6 percentile).
* **P2 Load Factor (2025)**: LAX maintained slightly fuller flights with an 81.6% load factor (79.8 percentile) compared to SNA's 79.7% (60.9 percentile).
* **P3 Seat Lag (2025 vs 2019)**: LAX recorded a seat lag of -3.8% (35.6 percentile), while SNA registered -5.6% (24.0 percentile).
* **P4 Fare Premium vs Distance (2025)**: SNA shows a strong fare premium of 14.9% above model expectation across 93 fare markets (81.2 percentile), whereas LAX shows a modest 3.7% premium across 90 markets (47.0 percentile).
* **Absolute Opportunity**: While SNA scores higher in demand pressure, LAX handles 36,790,362 passengers in CY2025 compared to SNA's 5,532,646 passengers. Because size is not factored into the score, LAX represents a significantly larger absolute market opportunity despite its lower pressure rank.

**Assumptions and limits**
* **Data & Scope**: Baseline comparisons use CY2025 relative to CY2019 across the 233 in-scope US airports handling at least 100,000 passengers. Jan-Aug 2026 data is tracked separately as a short-term trend and is not included in the score.
* **Congestion Data Unavailability**: The model evaluates demand growth and pricing power rather than physical gate shortages, runway delays, or tarmac queues (BTS TranStats delay data could not be reached). Renovation costs, gate counts, and ROI metrics are also not present in the dataset.
* **Methodological overlap**: Flight load factors contribute to both P2 (fullness) and P3 (seat lag).

**General knowledge, not from our data**
* SNA operates under a strict, legally binding annual passenger cap and night-time noise curfew that limits flight frequency and aircraft sizing.
* LAX functions as a major international transpacific gateway and hub, where international recovery timelines differ from domestic-heavy regional airports.

---

### S3 run 2: failed

**Analyst (turn 1):** What is the percentage of long haul flights out of Anchorage airport?

Tool calls: `long_haul_share({'airport': 'ANC'})` -> ok

**Agent** (11.0 s):

At Ted Stevens Anchorage International Airport (ANC), long-haul flights account for 99.1% of all international flights in CY2025, representing an estimated 15.8% to 20.6% of total airport departures.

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
- **Heavy international cargo focus**: Long-haul flight activity at ANC is overwhelmingly driven by air freight, accounting for 35,104 long-haul cargo flights versus 3,361 long-haul passenger flights out of 38,465 total long-haul flights.
- **International share**: Nearly all international flights to and from ANC meet the long-haul threshold, with 38,465 of the airport's 38,809 international flights covering long-haul routes.

**Assumptions and limits**
- **Definition**: Long haul is defined as a great-circle distance of at least 3,000 statute miles.
- **Data coverage**: Destination data is available only for international flights. Domestic legs of 3,000+ statute miles cannot be identified in the dataset, so the overall share of all departures may be higher than reported.
- **Departure range**: The 15.8% to 20.6% range accounts for reporting variations across data tables; the lower bound relies on domestic/international departure totals (r495), while the upper bound includes additional foreign cargo carrier legs recorded in the international segment table.
- **Cargo classification**: Cargo flights are identified using a rule-of-thumb (carrier-routes with zero passengers). Freight carried in the belly of passenger aircraft is counted under passenger flights.
- **Metric scope**: Long-haul share is an auxiliary traffic metric and is not part of the Capacity Pressure Score.

**General knowledge, not from our data**
- Anchorage International Airport is positioned along the polar great-circle routes connecting North America and Asia, functioning primarily as a major global cargo sorting and aircraft refueling stop.

---

### S4 run 2: passed

**Analyst (turn 1):** What is the unmet flight demand in SFO airport and why?

Tool calls: `get_airport_score({'airport': 'SFO'})` -> ok

**Agent** (11.7 s):

Unmet flight demand is not measured directly in our traffic data; instead, demand pressure is captured through proxies such as load factor, seat lag, and fare premiums. San Francisco International Airport (SFO) records a Capacity Pressure Score of 61.3 (ranked 72 of 233 in-scope US airports, based on 4 of 4 parts) with 26,493,111 departing passengers in CY2025.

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
* **P1 Passenger Growth (2025 vs 2019):** -5.0% raw value (percentile 17.6). Departing passengers declined from 27,877,799 in CY2019 to 26,493,111 in CY2025, keeping long-term passenger growth weak relative to national peers.
* **P2 Load Factor (2025):** 82.3% raw value (percentile 85.4). High flight fullness relative to other airports signals strong demand relative to scheduled seats (32,208,823 seats across 190,130 departures in 2025).
* **P3 Seat Lag (2025 vs 2019):** 0.2% raw value (percentile 70.4). Passenger growth slightly outpaced seat growth relative to 2019 baseline levels, indicating tight capacity alignment.
* **P4 Fare Premium vs Distance (2025):** 11.8% raw value (percentile 71.8 across 68 fare markets). Passengers pay a premium above expected fare levels for their trip distance, serving as another proxy for local demand pressure.

**Assumptions and limits**
* **Proxy measurement:** Unmet demand, gate availability, runway capacity, terminal space, construction costs, revenue potential, and ROI are not in the dataset. Load factor (P2), seat lag (P3), and fare premium (P4) serve as proxies for demand pressure.
* **Scope and baseline:** Includes US airports with at least 100,000 departing passengers in CY2025 (233 airports total), comparing CY2025 against pre-pandemic CY2019.
* **Double counting:** Load factor feeds into both P2 (2025 load factor) and P3 (seat lag).
* **Delays and congestion:** The score measures demand pressure, not flight delays or runway/gate congestion (BTS TranStats delay data could not be reached).
* **Trend (not in score):** For Jan-Aug 2026 vs Jan-Aug 2025, passenger counts changed by 0.0% (17,661,617 to 17,666,721), departures increased by 0.5%, and load factor adjusted from 82.4% to 81.5%.

**General knowledge, not from our data**
* SFO is known for severe weather-related delays during fog conditions due to its parallel runway configuration, which restricts arrival rates when visibility decreases.

---

### S2 run 3: passed

**Analyst (turn 1):** Compare LA and Santa Ana airport congestion levels.

Tool calls: `compare_airports({'airports': ['LA', 'Santa Ana']})` -> ok

**Agent** (10.2 s):

Our score measures **demand pressure** (growth and fullness), not operational congestion (there is no runway, gate, or flight delay data available in our data). Based on 4 of 4 parts, Santa Ana (SNA) shows higher demand pressure with a Capacity Pressure Score of 52.4 (national rank 112 of 233), compared to Los Angeles International Airport (LAX) with a score of 42.8 (national rank 161 of 233); note that 'LA' was read as LAX (other LA-area airports include BUR, LGB, and ONT).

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

- **P1 Passenger Growth (2025 vs 2019)**: SNA experienced passenger growth of 6.1% (43.3rd percentile), whereas LAX passenger traffic contracted by -15.2% (8.6th percentile).
- **P2 Load Factor (2025)**: LAX maintained a slightly higher load factor at 81.6% (79.8th percentile) compared to SNA at 79.7% (60.9th percentile).
- **P3 Seat Lag**: Both airports added seats faster than passenger demand grew relative to 2019 levels. LAX seat lag was -3.8% (35.6th percentile), while SNA seat lag was -5.6% (24.0th percentile).
- **P4 Fare Premium**: SNA commanded a significantly higher fare premium relative to flight distance at 14.9% (81.2th percentile across 93 fare markets), compared to LAX at 3.7% (47.0th percentile across 90 fare markets).
- **Airport Size Context**: While SNA has a higher pressure score, LAX handled 36,790,362 departing passengers in CY2025 compared to SNA's 5,532,646 passengers, meaning LAX may represent a larger absolute scale opportunity despite a lower score.

**Assumptions and limits**

- **Periods and Scope**: The primary comparison measures CY2025 against the CY2019 pre-COVID baseline, covering 233 US airports with at least 100,000 departing passengers in CY2025.
- **Demand Pressure vs Congestion**: The score reflects passenger traffic, load factors, seat growth differences, and fare premiums. It does not measure physical runway capacity, gate utilization, tarmac delays, or terminal crowding (delay data from BTS TranStats could not be reached).
- **Methodology overlap**: Load factor influences both P2 and P3.

**General knowledge, not from our data**

- John Wayne Airport (SNA) operates under local airport noise court stipulations and annual passenger capacity caps, which restrict total flight movements and peak-hour slot availability.
- Los Angeles International Airport (LAX) has been undertaking major multi-billion-dollar terminal renovations and landside access projects (such as the Automated People Mover) to handle long-term passenger flow.

---

### S3 run 3: failed

**Analyst (turn 1):** What is the percentage of long haul flights out of Anchorage airport?

Tool calls: `long_haul_share({'airport': 'ANC'})` -> ok

**Agent** (8.0 s):

At Ted Stevens Anchorage International Airport (ANC), long-haul flights account for 99.1% of all international flights in CY2025, and represent an estimated 15.8% to 20.6% of all departures.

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
The high share of long-haul flights at ANC is driven primarily by international cargo operations. Out of 38,465 total long-haul international flights recorded in CY2025, 35,104 were cargo flights and 3,361 were passenger flights. International flights total 38,809, with international passengers totaling 67,302. Across all airport activity, total departures stand at 88,001 (73,934 domestic and 14,067 international departures under table r495).

**Assumptions and limits**
- **Long-haul definition**: Great-circle distance of at least 3,000 statute miles.
- **Cargo definition**: Identified using a rule-of-thumb as carrier-routes with zero passengers; belly cargo on passenger flights is counted as passenger flights.
- **Data scope**: Only international flights have destination data to compute distances. Domestic legs of 3,000+ statute miles cannot be measured in this dataset, so the overall share of all departures may be slightly higher than reported.
- **Departure range**: The lower bound (15.8%) uses r495 international departures, while the upper bound (20.6%) uses the international table, as r495 leaves out certain foreign cargo carriers. International flights are counted in both directions (to and from the airport).
- **Not part of Capacity Pressure Score**: Long-haul share metrics are provided separately and do not feed into the Capacity Pressure Score or national rankings.

**General knowledge, not from our data**
- Anchorage (ANC) acts as a critical global refueling and logistics hub for air cargo transiting the North Pacific between Asia and North America.

---

### S4 run 3: passed

**Analyst (turn 1):** What is the unmet flight demand in SFO airport and why?

Tool calls: `get_airport_score({'airport': 'SFO'})` -> ok

**Agent** (11.8 s):

Unmet flight demand is not directly measured in the traffic data; instead, load factor (P2), seat lag (P3), and fare premiums (P4) serve as its proxies. San Francisco International Airport (SFO) records a Capacity Pressure Score of 61.3 out of 100 (national rank 72 of 233, based on 4 of 4 parts), indicating above-average demand pressure driven by high flight fullness and elevated fare premiums despite overall passenger traffic remaining below 2019 levels.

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

- **P1 Passenger Growth (2025 vs 2019):** -5.0% (17.6th percentile). SFO handled 26,493,111 departing passengers in CY2025 compared to 27,877,799 in CY2019, showing that overall volume has not yet returned to pre-pandemic levels.
- **P2 Load Factor (2025):** 82.3% (85.4th percentile). High average occupancy indicates that available seats are heavily utilized.
- **P3 Seat Lag (2025 vs 2019):** 0.2% (70.4th percentile). Passenger growth has slightly outpaced seat growth since 2019 (departures dropped from 213,016 in 2019 to 190,130 in 2025), showing tight capacity relative to traffic recovery.
- **P4 Fare Premium vs Distance (2025):** 11.8% (71.8th percentile across 68 fare markets). Fares at SFO average 11.8% above what stage distance predicts, indicating strong pricing power and potential suppressed demand.

**Assumptions and limits**

- **Proxies for unmet demand:** Traffic data cannot directly capture unbooked or priced-out passengers; high load factors, seat lag, and fare premiums act as indirect indicators of demand pressure.
- **Periods and scope:** Comparisons use CY2025 against the CY2019 pre-pandemic baseline, evaluated among 233 US airports with at least 100,000 annual passengers.
- **Demand pressure vs. congestion:** The score measures demand pressure (growth, fullness, fare pricing), not physical airfield or terminal congestion. There is no runway, gate, delay, cost, or ROI data included.
- **Methodological overlap:** Load factor influences both P2 directly and P3 via seat calculations.

**General knowledge, not from our data**

- SFO operates with closely spaced parallel runways that are susceptible to flow reductions and flight delays during low-visibility fog conditions.

---

