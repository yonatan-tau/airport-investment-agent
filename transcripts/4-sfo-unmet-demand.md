# Transcript: 4-sfo-unmet-demand

- Run: **demo run 2026-12-10** (`scripts/demo_run.py`)
- Snapshot: `data/`, fetched 2026-12-10
- Model order: gemini-3.5-flash, gemini-3.6-flash, gemini-3.5-flash-lite (fallback)
- Log: `logs/20261210-130824-8a0b.jsonl` (not committed)

---

**Analyst:** What is the unmet flight demand in SFO airport and why?

Tool calls (run in code):
- `get_airport_score({'airport': 'SFO'})` -> ok

**Agent** (gemini-3.5-flash):

Unmet flight demand is not measured directly by our data; however, proxies such as high load factors, seat lag, and fare premiums indicate moderate demand pressure at San Francisco International Airport (SFO). SFO earns a Capacity Pressure Score of **61.3 out of 100**, ranking **72nd** out of 233 in-scope US airports.

### SFO Capacity Pressure Summary

| Metric / Part | Value | Percentile / Rank |
| :--- | :--- | :--- |
| **Capacity Pressure Score** | **61.3** | Rank 72 of 233 |
| **CY2025 Passengers** | 26,493,111 | Large Hub (L) |
| **Score Basis** | Based on 4 of 4 parts | — |
| **P1 Passenger Growth (2025 vs 2019)** | -5.0% | 17.6th percentile |
| **P2 Load Factor (2025)** | 82.3% | 85.4th percentile |
| **P3 Seat Lag (2025 vs 2019)** | +0.2% | 70.4th percentile |
| **P4 Fare Premium vs Distance (2025)** | +11.8% (68 markets) | 71.8th percentile |

---

### Why

* **P1 Passenger Growth (-5.0% raw, 17.6th percentile):** Total passenger volume remains 5.0% below 2019 levels, placing SFO in the lower tail for pre-pandemic traffic recovery.
* **P2 Load Factor (82.3% raw, 85.4th percentile):** High average passenger occupancy per flight demonstrates significant demand relative to supplied seating capacity.
* **P3 Seat Lag (+0.2% raw, 70.4th percentile):** Passenger volume has contracted slightly less than seat capacity since 2019, indicating airline seat supply has slightly lagged behind demand recovery.
* **P4 Fare Premium (+11.8% raw, 71.8th percentile):** Average airfares across 68 fare markets sit 11.8% above what stage length predicts, signaling strong passenger willingness to pay.
* **Jan–Aug 2026 Trend (Not in score):** Departures rose 0.5% while passenger volume stayed flat (0.0% change), bringing the load factor to 81.5% compared to 82.4% during the same period in 2025.

---

### Assumptions and Limits

* **Unmet Demand Proxy:** Unmet demand is not directly captured in public segment data; P2 (load factor), P3 (seat lag), and P4 (fare premium) serve as indirect proxies.
* **Score Focus:** The Capacity Pressure Score measures demand growth, flight fullness, and pricing pressure—not physical terminal congestion, gate constraints, or runway delays (BTS TranStats delay data was unreachable).
* **Comparison Periods:** The baseline compares CY2025 against CY2019. The evaluation scope covers 233 US airports with at least 100,000 departing passengers in CY2025.
* **Methodology Limitations:** Load factor informs both P2 and P3 parts of the score calculation.

---

### General knowledge, not from our data

* SFO operates two sets of closely spaced parallel runways, making it particularly vulnerable to ground delay programs and air traffic congestion during low-visibility fog conditions common in the San Francisco Bay Area.

---

Chat summary:

```
[POD] chat summary (logs\20261210-130824-8a0b.jsonl)
   chat time: 12.9s (including the analyst's typing)
   model calls: 2 | latency total 12.8s, average 6.4s
   tokens: 5424 in, 817 out, 1738 thinking
   ESTIMATED cost (list price; we run on the free tier): $0.00000 per this chat, ~$0.00/day at 200 chats
   (cost covers 0 of 2 calls: no price for the other models)
```
