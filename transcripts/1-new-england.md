# Transcript: 1-new-england

- Run: **demo run 2026-12-10** (`scripts/demo_run.py`)
- Snapshot: `data/`, fetched 2026-12-10
- Model order: gemini-3.5-flash, gemini-3.6-flash, gemini-3.5-flash-lite (fallback)
- Log: `logs/20261210-130607-f116.jsonl` (not committed)

---

**Analyst:** Which airports in New England are strong candidates for terminal expansion?

Tool calls (run in code):
- `rank_airports({'region': 'New England'})` -> ok

**Agent** (gemini-3.5-flash):

In New England, **Tweed New Haven Airport (HVN)** demonstrates the highest demand pressure score (71.7, ranked 30th nationally), followed by **Burlington International (BTV)** (69.4, ranked 38th) and **Portland International Jetport (PWM)** (68.9, ranked 43rd). However, major hubs like **Boston Logan (BOS)** (54.2, ranked 101st) handle far larger passenger volumes (21,143,295 passengers in CY2025) and may represent larger absolute modernization opportunities despite lower score rankings.

### New England Airports Traffic and Pressure Summary

| Airport Code | Regional Rank | National Rank | Capacity Pressure Score | Parts Used | CY2025 Passengers | P1 Pax Growth (vs 2019) | P2 Load Factor (2025) | P3 Seat Lag | P4 Fare Premium |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **HVN** | 1 | 30 | 71.7 | 3 of 4 | 737,818 | 1413.5% (99.1 pct) | 75.3% (24.0 pct) | 5.8% (91.8 pct) | N/A (3 markets) |
| **BTV** | 2 | 38 | 69.4 | 4 of 4 | 709,116 | 3.2% (34.8 pct) | 81.3% (77.7 pct) | 0.1% (68.7 pct) | 44.2% (96.6 pct) |
| **PWM** | 3 | 43 | 68.9 | 4 of 4 | 1,287,476 | 18.2% (66.1 pct) | 82.4% (86.7 pct) | -4.0% (33.9 pct) | 20.8% (88.9 pct) |
| **ACK** | 4 | 65 | 63.1 | 4 of 4 | 150,552 | 12.0% (58.8 pct) | 63.2% (2.1 pct) | 6.1% (93.1 pct) | 90.1% (98.3 pct) |
| **BGR** | 5 | 85 | 57.1 | 3 of 4 | 437,565 | 39.6% (84.1 pct) | 80.0% (65.2 pct) | -5.8% (21.9 pct) | N/A (4 markets) |
| **BOS** | 6 | 101 | 54.2 | 4 of 4 | 21,143,295 | 1.9% (30.9 pct) | 81.6% (80.7 pct) | -0.3% (65.2 pct) | 2.3% (40.2 pct) |
| **BDL** | 7 | 156 | 43.4 | 4 of 4 | 3,289,186 | -1.6% (22.7 pct) | 80.0% (66.1 pct) | -3.0% (42.9 pct) | 2.6% (41.9 pct) |
| **PVD** | 8 | 202 | 30.3 | 4 of 4 | 2,122,707 | 7.5% (46.8 pct) | 77.8% (42.9 pct) | -6.5% (16.3 pct) | -7.5% (15.4 pct) |
| **ORH** | 9 | 209 | 24.7 | 3 of 4 | 106,212 | 9.4% (52.4 pct) | 66.1% (3.9 pct) | -6.2% (18.0 pct) | N/A (2 markets) |
| **MHT** | 10 | 213 | 23.9 | 4 of 4 | 686,314 | -19.7% (7.7 pct) | 76.0% (28.8 pct) | -5.8% (21.5 pct) | 1.0% (37.6 pct) |

---

### Why

- **HVN (Score 71.7)**: Highly driven by rapid passenger growth (P1 raw value: 1413.5%, 99.1 percentile) and seat lag (P3 raw value: 5.8%, 91.8 percentile). Its airfare part is missing due to having only 3 qualifying fare markets in 2025.
- **BTV (Score 69.4)**: Driven primarily by significant fare premiums above distance predictions (P4 raw value: 44.2%, 96.6 percentile) and strong load factors (P2 raw value: 81.3%, 77.7 percentile).
- **PWM (Score 68.9)**: Shows high demand pressure across multiple metrics, including an 82.4% load factor (86.7 percentile), 18.2% passenger growth since 2019 (66.1 percentile), and a 20.8% fare premium (88.9 percentile).
- **ACK (Score 63.1)**: Driven heavily by high fare premiums (P4 raw value: 90.1%, 98.3 percentile) and seat lag (P3 raw value: 6.1%, 93.1 percentile).
- **BOS (Score 54.2)**: Maintains high load factors (P2 raw value: 81.6%, 80.7 percentile) and steady seat utilization, but lower relative growth (P1 raw value: 1.9%) keeps its percentile score moderate compared to smaller, rapidly expanding regional airports.

---

### Assumptions and Limits

- **Scope**: Includes 10 airports in New England with at least 100,000 CY2025 passengers out of 233 in-scope nationwide airports. 14 smaller regional airports had fewer than 100,000 passengers and were excluded from scoring.
- **Comparison Baseline**: Passenger growth (P1) and seat lag (P3) compare CY2025 directly against CY2019 (pre-pandemic baseline).
- **Missing Parts**: Score calculation requires at least 5 qualifying contiguous-US fare markets for Part 4 (airfare premium). HVN (3 markets), BGR (4 markets), and ORH (2 markets) are evaluated based on 3 of 4 parts. Missing parts are omitted without penalty or artificial substitution.
- **Known Model Limitations**:
  - **Base-Year Distortion**: HVN's extreme growth percentage (1413.5%) stems from a very small 2019 passenger base.
  - **Seasonal & Island Distortion**: ACK's high fare premium reflects seasonal island air travel characteristics rather than standard mainland traffic pressures.
  - **Overlap**: Load factor influences both Part 2 (load factor percentile) and Part 3 (seat lag percentile).
- **Data Boundaries**: The Capacity Pressure Score measures overall **demand pressure** (growth, seat tightness, fare premium), **not physical terminal congestion, runway delays, gate constraints, or project ROI**. No delay data, gate counts, or construction cost data are included. High demand pressure points to potential capacity strain but does not alone establish a physical building requirement.

---

**Analyst:** and BDL?

Tool calls (run in code):
- `get_airport_score({'airport': 'BDL'})` -> ok

**Agent** (gemini-3.5-flash):

**Bradley International Airport (BDL)** ranks 7th in New England and 156th nationally with a Capacity Pressure Score of 43.4 based on 4 of 4 parts. While BDL is the second largest airport in New England by passenger volume (3,289,186 passengers in CY2025), its modest demand pressure score reflects flat growth compared to 2019 and moderate pricing dynamics.

### BDL Capacity Pressure Metrics

| Metric | Tool Value / Raw Value | Percentile (National) |
| :--- | :--- | :--- |
| **Capacity Pressure Score** | **43.4** (based on 4 of 4 parts) | National Rank: 156 of 233 (Regional Rank: 7 of 10) |
| **CY2025 Passengers** | 3,289,186 | — |
| **P1 Passenger Growth (2025 vs 2019)** | -1.6% | 22.7 percentile |
| **P2 Load Factor (2025)** | 80.0% | 66.1 percentile |
| **P3 Seat Lag (vs 2019)** | -3.0% | 42.9 percentile |
| **P4 Fare Premium vs Distance (2025)** | 2.6% (21 fare markets) | 41.9 percentile |
| **Jan–Aug 2026 Trend (Not in Score)** | Passengers: -4.5%, Load Factor: 81.3% | — |

---

### Why

- **P1 Passenger Growth (-1.6%, 22.7 percentile)**: BDL passenger volume in CY2025 remained slightly below pre-pandemic 2019 levels (3,289,186 vs 3,341,910 in 2019), placing it in the lower quartile nationwide for passenger expansion.
- **P2 Load Factor (80.0%, 66.1 percentile)**: Flight fullness is moderate-to-high, sitting near the national median.
- **P3 Seat Lag (-3.0%, 42.9 percentile)**: Capacity was added slightly faster than passenger growth relative to 2019, keeping seat availability balanced.
- **P4 Fare Premium (2.6%, 41.9 percentile)**: Yields and airfares closely mirror expected national distance-based baseline costs across its 21 tracked fare markets.
- **Jan–Aug 2026 Trend**: In the first eight months of 2026, passenger traffic decreased by -4.5% and departures dropped by -6.0% compared to Jan–Aug 2025, while load factor rose from 79.1% to 81.3%.

---

### Assumptions and Limits

- **Scope & Baseline**: BDL is evaluated among the 233 US airports with at least 100,000 CY2025 passengers. Growth (P1) and seat lag (P3) compare CY2025 performance to CY2019.
- **Trend Data**: The Jan–Aug 2026 trend data is presented separately and is not factored into the 0–100 score.
- **Data Boundaries**: The score measures **demand pressure** (traffic growth, seating tightness, fare premium), **not physical terminal congestion, delay bottlenecks, or project ROI**. Physical facility constraints (such as gate availability or terminal square footage) are not captured by these data sources.

---

Chat summary:

```
[POD] chat summary (logs\20261210-130607-f116.jsonl)
   chat time: 65.4s (including the analyst's typing)
   model calls: 4 | latency total 65.3s, average 16.3s
   tokens: 22283 in, 2669 out, 2661 thinking
   ESTIMATED cost (list price; we run on the free tier): $0.00000 per this chat, ~$0.00/day at 200 chats
   (cost covers 0 of 4 calls: no price for the other models)
```
