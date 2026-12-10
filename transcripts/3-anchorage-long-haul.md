# Transcript: 3-anchorage-long-haul

- Run: **demo run 2026-12-10 final** (`scripts/demo_run.py`)
- Snapshot: `data/`, fetched 2026-12-10
- Model order: gemini-3.5-flash, gemini-3.6-flash, gemini-3.5-flash-lite (fallback)
- Log: `logs/20261210-165715-382b.jsonl` (not committed)

---

**Analyst:** What is the percentage of long haul flights out of Anchorage airport?

Tool calls (run in code):
- `long_haul_share({'airport': 'ANC'})` -> ok

**Agent** (gemini-3.5-flash):

In CY2025 at Ted Stevens Anchorage International Airport (ANC), long-haul flights account for 99.1% of all international flights, while the long-haul share of total airport departures is estimated between 15.8% and 20.6%.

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

**Why**:
The overwhelming majority of long-haul flights at ANC consist of international cargo traffic. Out of 38,465 long-haul international flights (counted in both directions), 35,104 were cargo flights and 3,361 were passenger flights. In total, ANC logged 38,809 international flights and 67,302 international passengers in CY2025.

**Assumptions and limits**:
- **Long-haul definition**: Flights with a great-circle distance of at least 3,000 statute miles.
- **Cargo classification**: Uses a rule of thumb where cargo is defined as any carrier-route with zero passengers. Belly cargo on passenger flights is counted as passenger flights.
- **Data availability**: Destination distance data is only available for international flights in this dataset, so any domestic legs of 3,000+ statute miles are not counted.
- **Departure share range**: The lower bound (15.8%) uses total departures from the r495 traffic summary (88,001 total departures, 73,934 domestic, and 14,067 international). The upper bound (20.6%) uses the international table, which captures foreign cargo carriers not fully reported in r495.
- **Score context**: Long-haul share is provided for operational context and is not part of the Capacity Pressure Score.

**General knowledge, not from our data**:
Ted Stevens Anchorage International Airport functions as a major global transpacific freighter refueling hub due to its location near the great-circle route connecting major North American and Asian commercial centers.

---

Chat summary:

```
[POD] chat summary (logs\20261210-165715-382b.jsonl)
   chat time: 10.0s (including the analyst's typing)
   model calls: 2 | latency total 10.0s, average 5.0s
   tokens: 4997 in, 429 out, 1244 thinking
   ESTIMATED cost (paid-tier list prices): $0.02255 per this chat, ~$4.51/day at 200 chats
```
