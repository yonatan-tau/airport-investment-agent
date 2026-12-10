# Transcript: 4-sfo-unmet-demand

- Run: **demo run 2026-12-10 final** (`scripts/demo_run.py`)
- Snapshot: `data/`, fetched 2026-12-10
- Model order: gemini-3.5-flash, gemini-3.6-flash, gemini-3.5-flash-lite (fallback)
- Log: `logs/20261210-165726-bb9d.jsonl` (not committed)

---

**Analyst:** What is the unmet flight demand in SFO airport and why?

Tool calls (run in code):
- `get_airport_score({'airport': 'SFO'})` -> ok

**Agent** (gemini-3.5-flash):

Unmet flight demand is not measured directly in our data; instead, load factor (P2), seat lag (P3), and fare premium (P4) serve as proxies for demand pressure. San Francisco International Airport (SFO) achieves a Capacity Pressure Score of 61.3 out of 100 (national rank 72 of 233, based on 4 of 4 parts), indicating moderate-to-high demand pressure driven primarily by high plane occupancy and above-average fare premiums.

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
- **P1 Passenger Growth (2025 vs 2019)**: -5.0% (percentile 17.6). Passenger volume in CY2025 (26,493,111) remains slightly below pre-pandemic CY2019 levels (27,877,799).
- **P2 Load Factor (2025)**: 82.3% (percentile 85.4). Planes operating at SFO are consistently full, sitting in the top 15% of in-scope airports nationwide.
- **P3 Seat Lag (2025 vs 2019)**: 0.2% (percentile 70.4). Passenger growth has slightly outpaced seat capacity restoration since 2019.
- **P4 Fare Premium vs Distance (2025)**: 11.8% (percentile 71.8 across 68 fare markets). Airfares at SFO are 11.8% higher than expected given flight distances, signaling strong willingness to pay and potential pricing pressure.

**Assumptions and limits**
- Unmet demand is not directly captured; high load factors (P2), seat lag (P3), and fare premiums (P4) are used as proxy indicators.
- The Capacity Pressure Score measures demand pressure based on traffic patterns, not runway, gate, or air traffic delay congestion (delay data from BTS TranStats could not be reached).
- The score points to demand pressure, not to specific terminal infrastructure decisions.
- Comparisons use CY2025 against CY2019 baseline across 233 in-scope US airports with at least 100,000 passengers in CY2025. Load factor feeds into both P2 and P3.

**General knowledge, not from our data**
SFO experiences operational delay sensitivity due to its closely spaced parallel runways during foggy or low-visibility weather conditions, and serves as United Airlines' primary West Coast transpacific hub.

---

Chat summary:

```
[POD] chat summary (logs\20261210-165726-bb9d.jsonl)
   chat time: 8.6s (including the analyst's typing)
   model calls: 2 | latency total 8.5s, average 4.3s
   tokens: 5794 in, 574 out, 1038 thinking
   ESTIMATED cost (paid-tier list prices): $0.02320 per this chat, ~$4.64/day at 200 chats
```
