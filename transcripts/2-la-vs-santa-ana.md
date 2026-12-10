# Transcript: 2-la-vs-santa-ana

- Run: **demo run 2026-12-10 final** (`scripts/demo_run.py`)
- Snapshot: `data/`, fetched 2026-12-10
- Model order: gemini-3.5-flash, gemini-3.6-flash, gemini-3.5-flash-lite (fallback)
- Log: `logs/20261210-165705-7003.jsonl` (not committed)

---

**Analyst:** Compare LA and Santa Ana airport congestion levels.

Tool calls (run in code):
- `compare_airports({'airports': ['LA', 'Santa Ana']})` -> ok

**Agent** (gemini-3.5-flash):

John Wayne Airport (SNA) exhibits higher demand pressure than Los Angeles International Airport (LAX), scoring 52.4 (national rank 112 of 233, based on 4 of 4 parts) compared to LAX's 42.8 (national rank 161 of 233, based on 4 of 4 parts). Please note that our methodology evaluates demand pressure rather than physical congestion, as runway, gate, and delay data are unavailable. 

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

*(Note: "LA" was read as LAX; other LA-area airports include BUR, LGB, and ONT. "Santa Ana" was read as SNA.)*

**Why**
- **P1 Passenger Growth (2025 vs 2019):** SNA experienced positive growth of 6.1% (43.3 percentile), whereas LAX saw a decline of -15.2% (8.6 percentile).
- **P2 Load Factor (2025):** LAX recorded a higher load factor of 81.6% (79.8 percentile) compared to SNA's 79.7% (60.9 percentile).
- **P3 Seat Lag:** Both airports saw capacity grow faster than passengers relative to 2019, with LAX at -3.8% (35.6 percentile) and SNA at -5.6% (24.0 percentile).
- **P4 Fare Premium vs Distance:** SNA displays a strong fare premium of 14.9% (81.2 percentile across 93 markets), while LAX showed a lower fare premium of 3.7% (47.0 percentile across 90 markets).

**Assumptions and limits**
- **Timeframes & Scope:** Baseline compares CY2025 to pre-COVID CY2019 across 233 US airports with at least 100,000 departing passengers in CY2025.
- **Congestion vs Demand Pressure:** The metrics evaluate demand pressure (growth, aircraft fullness, and relative pricing) rather than delay data, runway throughput, or gate availability (BTS TranStats delay data could not be reached).
- **Unmet Demand:** Unmet demand is not directly measured; P2, P3, and P4 serve as proxies.
- **Airport Size Context:** While SNA ranks higher in pressure metrics, LAX is vastly larger with 36,790,362 passengers in CY2025 compared to SNA's 5,532,646 passengers, making LAX a larger absolute terminal investment market despite its lower pressure score.

**General knowledge, not from our data**
- John Wayne Airport (SNA) operates under a court-mandated Access Plan that caps annual passengers, limits commercial departures, and enforces strict evening noise curfews.
- Los Angeles International Airport (LAX) is a primary international gateway that has recently undergone multi-billion-dollar terminal capital modernization programs and landside infrastructure additions (such as the Automated People Mover).

---

Chat summary:

```
[POD] chat summary (logs\20261210-165705-7003.jsonl)
   chat time: 10.9s (including the analyst's typing)
   model calls: 2 | latency total 10.9s, average 5.5s
   tokens: 7181 in, 685 out, 1701 thinking
   ESTIMATED cost (paid-tier list prices): $0.03225 per this chat, ~$6.45/day at 200 chats
```
