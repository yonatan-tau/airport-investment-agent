# Transcript: 2-la-vs-santa-ana

- Run: **demo run 2026-12-10** (`scripts/demo_run.py`)
- Snapshot: `data/`, fetched 2026-12-10
- Model order: gemini-3.5-flash, gemini-3.6-flash, gemini-3.5-flash-lite (fallback)
- Log: `logs/20261210-130712-8262.jsonl` (not committed)

---

**Analyst:** Compare LA and Santa Ana airport congestion levels.

Tool calls (run in code):
- `compare_airports({'airports': ['LA', 'Santa Ana']})` -> ok

**Agent** (gemini-3.5-flash):

Our analysis measures **demand pressure** rather than physical operational congestion (such as gate, runway, or flight delays). John Wayne Airport (SNA) shows higher overall demand pressure than Los Angeles International Airport (LAX), scoring 52.4 (ranked 112th nationally out of 233) versus LAX's 42.8 (ranked 161st). 

*(Note: "LA" was evaluated as Los Angeles International Airport [LAX]; other LA-area airports include BUR, LGB, and ONT. "Santa Ana" was evaluated as John Wayne Airport [SNA].)*

### Capacity Pressure Comparison

| Metric | Los Angeles International (LAX) | John Wayne Airport (SNA) |
| :--- | :--- | :--- |
| **Capacity Pressure Score** | **42.8** | **52.4** |
| **National Rank** | 161 of 233 | 112 of 233 |
| **Score Completeness** | based on 4 of 4 parts | based on 4 of 4 parts |
| **CY2025 Passengers** | 36,790,362 (36.8M) | 5,532,646 (5.5M) |
| **P1 Passenger Growth (2025 vs 2019)** | -15.2% (8.6 percentile) | 6.1% (43.3 percentile) |
| **P2 Load Factor (2025)** | 81.6% (79.8 percentile) | 79.7% (60.9 percentile) |
| **P3 Seat Lag (2025 vs 2019)** | -3.8% (35.6 percentile) | -5.6% (24.0 percentile) |
| **P4 Fare Premium vs Distance (2025)** | 3.7% (47.0 percentile) | 14.9% (81.2 percentile) |

---

### Why

* **P1 Passenger Growth:** SNA expanded by 6.1% relative to 2019 levels (43.3 percentile), whereas LAX passenger counts contracted by -15.2% (8.6 percentile).
* **P2 Load Factor:** LAX operates with fuller planes at an 81.6% load factor (79.8 percentile) compared to SNA’s 79.7% (60.9 percentile).
* **P3 Seat Lag:** Both airports exhibit negative seat lag (-3.8% at LAX, -5.6% at SNA), indicating seat growth outpaced passenger recovery relative to 2019.
* **P4 Fare Premium:** SNA commands a strong 14.9% fare premium over distance predictions (81.2 percentile), pointing to high local yield pressure, compared to a modest 3.7% fare premium at LAX (47.0 percentile).

---

### Assumptions and limits

* **Demand Pressure vs. Congestion:** The Capacity Pressure Score reflects growth, fullness, and yield pressure rather than tarmac delays, runway hold times, or gate queues (BTS TranStats delay data could not be reached).
* **Comparison Period & Scope:** Comparisons are based on CY2025 traffic against the pre-COVID baseline of CY2019 across the 233 in-scope US airports with at least 100,000 departing passengers.
* **Scale Considerations:** Although SNA has a higher pressure score, LAX handles nearly seven times as many passengers (36.8M vs 5.5M in CY2025), so LAX may represent a larger absolute capital investment opportunity despite lower relative pressure metrics.

---

### General knowledge, not from our data

* SNA is subject to strict local noise abatement regulations and a regulatory passenger capacity cap (the Phase 2 Access Plan), which artificially constrains flight operations and contributes to elevated average fares.
* LAX has been undergoing a long-term, multi-billion-dollar Landside Access Modernization Program (LAMP), including an Automated People Mover and central terminal infrastructure overhauls.

---

Chat summary:

```
[POD] chat summary (logs\20261210-130712-8262.jsonl)
   chat time: 14.7s (including the analyst's typing)
   model calls: 2 | latency total 14.7s, average 7.4s
   tokens: 6376 in, 951 out, 1898 thinking
   ESTIMATED cost (list price; we run on the free tier): $0.00000 per this chat, ~$0.00/day at 200 chats
   (cost covers 0 of 2 calls: no price for the other models)
```
