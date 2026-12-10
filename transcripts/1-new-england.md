# Transcript: 1-new-england

- Run: **demo run 2026-12-10 final** (`scripts/demo_run.py`)
- Snapshot: `data/`, fetched 2026-12-10
- Model order: gemini-3.5-flash, gemini-3.6-flash, gemini-3.5-flash-lite (fallback)
- Log: `logs/20261210-165624-8a8a.jsonl` (not committed)

---

**Analyst:** Which airports in New England are strong candidates for terminal expansion?

Tool calls (run in code):
- `rank_airports({'region': 'New England'})` -> ok

**Agent** (gemini-3.5-flash):

Based on the Capacity Pressure Score, Tweed New Haven Airport (HVN, score 71.7) shows the highest relative demand pressure in New England, followed by Patrick Leahy Burlington International Airport (BTV, score 69.4) and Portland International Jetport (PWM, score 68.9). However, large hubs like Boston Logan International Airport (BOS, score 54.2 with 21,143,295 passengers) may represent larger absolute investment scale despite a lower relative score.

| Airport | Code | Regional Rank | National Rank | Capacity Pressure Score | N of 4 Parts | CY2025 Passengers | P1 Passenger Growth (2025 vs 2019) | P2 Load Factor (2025) | P3 Seat Lag (2025 vs 2019) | P4 Fare Premium (2025) |
|---|---|---|---|---|---|---|---|---|---|---|
| Tweed New Haven Airport | HVN | 1 | 30 | 71.7 | 3 of 4 | 737,818 | 1413.5% (99.1st pct) | 75.3% (24th pct) | 5.8% (91.8th pct) | N/A (3 markets) |
| Patrick Leahy Burlington International Airport | BTV | 2 | 38 | 69.4 | 4 of 4 | 709,116 | 3.2% (34.8th pct) | 81.3% (77.7th pct) | 0.1% (68.7th pct) | 44.2% (96.6th pct) |
| Portland International Jetport | PWM | 3 | 43 | 68.9 | 4 of 4 | 1,287,476 | 18.2% (66.1st pct) | 82.4% (86.7th pct) | -4% (33.9th pct) | 20.8% (88.9th pct) |
| Nantucket Memorial Airport | ACK | 4 | 65 | 63.1 | 4 of 4 | 150,552 | 12% (58.8th pct) | 63.2% (2.1st pct) | 6.1% (93.1st pct) | 90.1% (98.3rd pct) |
| Bangor International Airport | BGR | 5 | 85 | 57.1 | 3 of 4 | 437,565 | 39.6% (84.1st pct) | 80% (65.2nd pct) | -5.8% (21.9th pct) | N/A (4 markets) |
| Boston Logan International Airport | BOS | 6 | 101 | 54.2 | 4 of 4 | 21,143,295 | 1.9% (30.9th pct) | 81.6% (80.7th pct) | -0.3% (65.2nd pct) | 2.3% (40.2nd pct) |
| Bradley International Airport | BDL | 7 | 156 | 43.4 | 4 of 4 | 3,289,186 | -1.6% (22.7th pct) | 80% (66.1st pct) | -3% (42.9th pct) | 2.6% (41.9th pct) |
| Rhode Island T. F. Green International Airport | PVD | 8 | 202 | 30.3 | 4 of 4 | 2,122,707 | 7.5% (46.8th pct) | 77.8% (42.9th pct) | -6.5% (16.3rd pct) | -7.5% (15.4th pct) |
| Worcester Regional Airport | ORH | 9 | 209 | 24.7 | 3 of 4 | 106,212 | 9.4% (52.4th pct) | 66.1% (3.9th pct) | -6.2% (18th pct) | N/A (2 markets) |
| Manchester-Boston Regional Airport | MHT | 10 | 213 | 23.9 | 4 of 4 | 686,314 | -19.7% (7.7th pct) | 76% (28.8th pct) | -5.8% (21.5th pct) | 1% (37.6th pct) |

### Why
- **HVN (Tweed New Haven)** ranks #1 regionally due to massive P1 passenger growth of 1,413.5% (99.1st percentile nationally) and high P3 seat lag of 5.8% (91.8th percentile), despite a lower P2 load factor of 75.3% (24th percentile).
- **BTV (Burlington)** is elevated primarily by a high P4 fare premium of 44.2% (96.6th percentile) and strong P2 load factor of 81.3% (77.7th percentile).
- **PWM (Portland)** shows strong overall demand balance across P2 load factor (82.4%, 86.7th percentile), P4 fare premium (20.8%, 88.9th percentile), and moderate P1 passenger growth (18.2%, 66.1st percentile).
- **ACK (Nantucket)** is driven by P4 fare premium (90.1%, 98.3rd percentile) and P3 seat lag (6.1%, 93.1st percentile).
- **BOS (Boston Logan)** ranks #6 regionally (national rank 101) with a 54.2 score. Its primary driver is a strong P2 load factor of 81.6% (80.7th percentile), but its P1 growth of 1.9% (30.9th percentile) keeps its overall score lower relative to smaller regional airports.

### Assumptions and limits
- **Scope**: Includes 10 New England airports (in CT, MA, ME, NH, RI, VT) with at least 100,000 passengers in CY2025; 14 smaller airports in the region fell below this floor and have no score.
- **Periods**: Comparison compares CY2025 traffic against the pre-COVID baseline of CY2019.
- **Demand Pressure vs. Congestion**: The score measures traffic growth, load factor fullness, seat lag, and fare premiums. It points to demand pressure, not physical terminal congestion, delays, runway capacity, or gate shortages (delay data from BTS TranStats could not be reached). It does not indicate a building decision or that an airport directly needs a terminal.
- **Methodology Limitations**: 
  - HVN's extreme P1 growth reflects expansion off a very small 2019 baseline.
  - ACK's high fare premium reflects seasonal island market characteristics rather than standard network pressure.
  - Load factor feeds into both P2 and P3.
  - Airports with 3 of 4 parts (HVN, BGR, ORH) lack the required minimum of 5 top fare markets (HVN has 3, BGR has 4, ORH has 2) to calculate P4.

### General knowledge, not from our data
- Boston Logan (BOS) functions as the primary international gateway hub for New England. Even modest percentage gains translate into substantial absolute passenger volumes compared to smaller regional airports.

---

**Analyst:** and BDL?

Tool calls (run in code):
- `get_airport_score({'airport': 'BDL'})` -> ok

**Agent** (gemini-3.5-flash):

Bradley International Airport (BDL) ranks 7th in New England and 156th nationally with a Capacity Pressure Score of 43.4 based on 4 of 4 parts, reflecting moderate demand pressure despite being the second-largest passenger airport in the region with 3,289,186 passengers in CY2025.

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
- **P1 passenger growth (2025 vs 2019)**: -1.6% (22.7th percentile), as CY2025 traffic of 3,289,186 passengers remains slightly below CY2019 volume (3,341,910).
- **P2 load factor (2025)**: 80.0% (66.1st percentile), showing moderate seat utilization.
- **P3 seat lag (2025 vs 2019)**: -3.0% (42.9th percentile), indicating seat additions slightly outpaced passenger recovery since 2019.
- **P4 fare premium vs distance (2025)**: 2.6% (41.9th percentile) across 21 fare markets, aligning closely with distance-predicted pricing.

### Assumptions and limits
- **Scope & Baseline**: In-scope US airport (over 100,000 annual passengers); comparison evaluates CY2025 traffic against the CY2019 baseline.
- **Demand Pressure vs. Congestion**: The score measures demand pressure, not physical terminal congestion, delay statistics, or gate availability. It indicates traffic dynamics rather than a specific renovation or building decision.
- **Short-Term Trend**: The Jan-Aug 2026 trend is listed separately and is not part of the score. During this period, passenger traffic fell 4.5% (2,225,578 to 2,125,211) and departures fell 6.0%, while the load factor rose from 79.1% to 81.3%.

### General knowledge, not from our data
- Bradley International Airport serves as the main commercial airport for the Hartford, Connecticut and Springfield, Massachusetts urban corridors, operating primarily as a regional origin-and-destination facility.

---

Chat summary:

```
[POD] chat summary (logs\20261210-165624-8a8a.jsonl)
   chat time: 40.1s (including the analyst's typing)
   model calls: 4 | latency total 40.0s, average 10.0s
   tokens: 23711 in, 2352 out, 5584 thinking
   ESTIMATED cost (paid-tier list prices): $0.10699 per this chat, ~$21.40/day at 200 chats
```
